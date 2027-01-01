"""What a vector or map page may not show: leaks, errors, weak or spilling text.

The audit of ``render_video.py`` samples the page and asks this module. World
films have their own, stricter measures in ``film_gates.py``.
"""

from __future__ import annotations

import re

CONTRAST_NORMAL_MIN = 4.5
CONTRAST_LARGE_MIN = 3.0
CONTRAST_LARGE_PX = 24.0
CONTRAST_BOLD_PX = 18.66
LOCAL_ROOTS = (
    "home",
    "Users",
    "var",
    "tmp",
    "usr",
    "opt",
    "etc",
    "srv",
    "root",
    "private",
    "proc",
    "sys",
    "run",
    "dev",
    "mnt",
    "media",
)
INTERNAL_TOOL_NAMES = (
    "oc-validate",
    "render-venv",
    "video-rerender",
    "video-pilot",
    "oc/lanes",
    "lanes/",
    "xdg-data",
    "bwrap",
)
LEAK_RULES: list[tuple[str, "re.Pattern[str]"]] = [
    (
        "local-absolute-path",
        re.compile(
            r"(?<![\w.])(?:/" + "|/".join(LOCAL_ROOTS) + r")/[\w.-]+(?:/[\w.-]+)*/?"
        ),
    ),
    (
        "local-relative-path",
        re.compile(r"(?<![\w.])\.{1,2}/[\w.-]+/[\w.-]+(?:/[\w.-]+)*/?"),
    ),
    ("home-dir", re.compile(r"(?<![\w.])~[\w.-]+/")),
    (
        "private-address",
        re.compile(
            r"(?<!\d)(?:10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|"
            r"172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2})(?!\d)"
        ),
    ),
    (
        "private-domain",
        re.compile(
            r"(?<![\w.-])[\w-]+(?:\.[\w-]+)*\.(?:internal|local|lan|corp|home)(?![\w.-])"
        ),
    ),
    ("localhost", re.compile(r"(?<![\w.-])localhost(?![\w.-])")),
]
MARKDOWN_RULES: list[tuple[str, "re.Pattern[str]"]] = [
    ("inline-code", re.compile(r"`")),
    ("emphasis", re.compile(r"\*\*[^*\n]+\*\*")),
    ("link-syntax", re.compile(r"\[[^\]\n]+\]\([^)\n]*\)")),
    ("heading-mark", re.compile(r"(?m)^#{1,6}\s+\S")),
]
ERROR_TEXT_RULES: list[tuple[str, "re.Pattern[str]"]] = [
    ("traceback", re.compile(r"Traceback \(most recent call last\)")),
    ("exception", re.compile(r"\b[A-Za-z_]+(?:Error|Exception):")),
    ("error-line", re.compile(r"(?mi)^\s*error:")),
]

# One sampled frame: its text, the contrast of each string, and strings that
# leave their box or sit on each other. A gradient behind a text is skipped.
PROBE = r"""(t) => {
  window.renderAtTime(t);
  const color = (v) => { const p = String(v || "").match(/[\d.]+/g); return p && (p.length < 4 || Number(p[3]) >= 0.95) ? v : null; };
  const seen = (n) => { for (; n && n.nodeType === 1; n = n.parentElement) { const s = getComputedStyle(n);
    if (s.visibility === "hidden" || s.display === "none" || parseFloat(s.opacity) <= 0.05) return false; } return true; };
  const behind = (n) => { for (; n; n = n.parentElement) { const s = getComputedStyle(n);
    if (s.backgroundImage !== "none") return null; if (s.backgroundColor !== "rgba(0, 0, 0, 0)") return color(s.backgroundColor); } return null; };
  const contrast = [], overflow = [], painted = [];
  document.querySelectorAll("#stage *").forEach((n) => {
    const own = Array.from(n.childNodes).filter((c) => c.nodeType === 3 && c.textContent.trim());
    if (!own.length || !seen(n)) return;
    const range = document.createRange(); range.selectNodeContents(n);
    const box = range.getBoundingClientRect(), style = getComputedStyle(n), text = n.textContent.trim();
    const desc = n.tagName.toLowerCase() + (n.id ? "#" + n.id : "");
    if (!box.width || !box.height) return;
    const bg = behind(n);
    if (bg) contrast.push({ desc, fg: style.color, bg, size: parseFloat(style.fontSize), bold: parseInt(style.fontWeight, 10) >= 600, painted: true });
    const frame = document.getElementById("stage").getBoundingClientRect();
    const spill = Math.max(frame.left - box.left, frame.top - box.top, box.right - frame.right, box.bottom - frame.bottom) - 2;
    if (spill > 0) overflow.push({ desc, text, kind: "container", spill });
    painted.push({ n, text, box });
  });
  painted.forEach((a, i) => painted.slice(i + 1).forEach((b) => {
    if (a.n.contains(b.n) || b.n.contains(a.n)) return;
    const w = Math.min(a.box.right, b.box.right) - Math.max(a.box.left, b.box.left);
    const h = Math.min(a.box.bottom, b.box.bottom) - Math.max(a.box.top, b.box.top);
    if (w > 0 && h > 0 && (w * h) / Math.min(a.box.width * a.box.height, b.box.width * b.box.height) > 0.3)
      overflow.push({ desc: "text", kind: "overlap", spill: 1, text: a.text + " / " + b.text });
  }));
  return { text: document.body.innerText, contrast, overflow };
}"""


def _parse_rgb(text) -> tuple[float, float, float] | None:
    """The channels of an ``rgb(...)``/``rgba(...)`` computed color, or None."""
    match = re.search(
        r"rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)", str(text or "")
    )
    if match is None:
        return None
    return (float(match.group(1)), float(match.group(2)), float(match.group(3)))


def _relative_luminance(rgb: tuple[float, float, float]) -> float:
    """The WCAG relative luminance of an sRGB triple."""

    def channel(value: float) -> float:
        scaled = value / 255.0
        return scaled / 12.92 if scaled <= 0.04045 else ((scaled + 0.055) / 1.055) ** 2.4

    return (
        0.2126 * channel(rgb[0])
        + 0.7152 * channel(rgb[1])
        + 0.0722 * channel(rgb[2])
    )


def contrast_ratio(foreground, background) -> float:
    """The WCAG contrast ratio of two sRGB triples (1.0 to 21.0)."""
    lighter = max(_relative_luminance(foreground), _relative_luminance(background))
    darker = min(_relative_luminance(foreground), _relative_luminance(background))
    return (lighter + 0.05) / (darker + 0.05)


def contrast_findings(frames: list[dict]) -> list[str]:
    """The contrast refusals (R040): painted text that does not read.

    Each finding names the node, the two colors and the ratio it falls
    short by. A node whose backdrop cannot be measured — a gradient, a
    missing background — is skipped rather than guessed.
    """
    findings: list[str] = []
    seen: set[tuple] = set()
    for frame_index, frame in enumerate(frames):
        for node in frame.get("contrast") or []:
            if not node.get("painted"):
                continue
            foreground = _parse_rgb(node.get("fg"))
            background = _parse_rgb(node.get("bg"))
            if foreground is None or background is None:
                continue
            key = (node.get("desc"), node.get("fg"), node.get("bg"))
            if key in seen:
                continue
            seen.add(key)
            ratio = contrast_ratio(foreground, background)
            size = float(node.get("size") or 0)
            bold = bool(node.get("bold"))
            large = size >= CONTRAST_LARGE_PX or (bold and size >= CONTRAST_BOLD_PX)
            floor = CONTRAST_LARGE_MIN if large else CONTRAST_NORMAL_MIN
            if ratio < floor:
                findings.append(
                    f"rendered frame {frame_index}: CONTRAST_LOW — "
                    f"{node.get('desc')} paints {node.get('fg')} on "
                    f"{node.get('bg')}, contrast {ratio:.2f}:1, under the "
                    f"{floor:.1f}:1 floor for "
                    f"{'large' if large else 'normal'} text; repaint the "
                    "text or give it a readable backdrop"
                )
    return findings


def overflow_findings(frames: list[dict]) -> list[str]:
    """The overflow refusals (R048): painted strings that spill or collide.

    Each finding names the node and the string it crosses its container
    with, by how many pixels, or the two strings that sit on each other. A
    string the frame keeps fully inside its card passes.
    """
    findings: list[str] = []
    seen: set[tuple] = set()
    for frame_index, frame in enumerate(frames):
        for item in frame.get("overflow") or []:
            key = (item.get("kind"), item.get("desc"), item.get("text"))
            if key in seen:
                continue
            seen.add(key)
            if item.get("kind") == "overlap":
                findings.append(
                    f"rendered frame {frame_index}: TEXT_OVERFLOW — "
                    f"{item.get('text')!r} sit on each other; move them apart "
                    "or give each string its own card"
                )
            else:
                findings.append(
                    f"rendered frame {frame_index}: TEXT_OVERFLOW — "
                    f"{item.get('desc')} paints {item.get('text')!r} past its "
                    f"container by {float(item.get('spill') or 0):.1f}px; shrink "
                    "the text, widen the card or move the label inside its box"
                )
    return findings


def _scan(where: str, text: str, rules) -> list[str]:
    return [
        f"{where}: {rule} hit {match.group(0)!r}"
        for rule, pattern in rules
        for match in pattern.finditer(text)
    ]


def text_findings(texts: dict[str, str]) -> list[str]:
    """Leaks of the build host, markup and failure messages, by place."""
    tools = [("internal-tool", re.compile(re.escape(n))) for n in INTERNAL_TOOL_NAMES]
    rules = [*LEAK_RULES, *tools, *MARKDOWN_RULES, *ERROR_TEXT_RULES]
    found = [f for where, text in texts.items() for f in _scan(where, text, rules)]
    return list(dict.fromkeys(found))


def findings(manifest: dict, frames: list[dict]) -> list[str]:
    """Every refusal of one audit: the page's own text, then each frame."""
    texts = {
        f"manifest {key}": str(manifest.get(key) or "") for key in ("title", "tagline")
    }
    texts |= {f"rendered frame {i}": f["text"] for i, f in enumerate(frames)}
    return text_findings(texts) + contrast_findings(frames) + overflow_findings(frames)
