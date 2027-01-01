#!/usr/bin/env python3
"""Build driver for the repository-style video (explainer-video skill).

Assembles one repository's video end to end with the skill's own CLIs:
narration through the skill's ``narrate.py`` CLI, a manifest whose every
beat resolves its declared scene from the repository itself (README lead,
architecture SVG, spec counts, catalogue chains under the joinable-window
rule, real terminal captures from a fresh empty environment), the mix, the
mandatory ``--audit`` contact sheet, the parallel master render and the
report stills. The build refuses on any claim finding before the audit.

Chain scenes are selected from the use-case catalogue by rule: the painted
window of at most six hops must involve the repository itself as a hop and
every painted hop must be EXISTS with at most one INFERRABLE; successive
chain scenes take the longest qualifying chains first and a chain scene
with no unused qualifying chain is dropped — repainted as its own sentence
— rather than showing gaps.

Usage:
  python scripts/build_repo_video.py --repo-name medulla --repo-dir <repo> \
      --out-dir project --skill-dir . \
      --tokens-dir <tokens package> --catalogue <catalogue>/questions.md \
      --wheelhouse <wheel dir> --work-dir <transient work dir> \
      --model <engine model> --voices <engine voices> --jobs 8
"""

from __future__ import annotations

import argparse
import base64
import importlib.util
import json
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

STILL_KINDS = ("title", "diagram", "chain", "stat", "terminal", "endcard")

CHAIN_CAP = 6
INSTALL_HEAD_LINES = 3
JOINABLE = ("EXISTS", "INFERRABLE")

# A capture carrying any of these is a failure, never a frame: an error on
# screen is the build refusing, not a scene painting (US-EXPLAINER-VIDEO-R031).
ERROR_CAPTURE = re.compile(
    r"Traceback \(most recent call last\)|"
    r"\b(?:[A-Za-z_]+\.)?(?:ModuleNotFound|Import|Runtime|Value|Key|Attribute)Error|"
    r"^\s*error:|^\s*ERROR:|\bFAILED\b",
    re.MULTILINE,
)


def strip_markdown(text: str) -> str:
    """The plain reading text a frame carries: markdown marks removed.

    A frame paints reading text, not source: inline code backticks, emphasis
    markers, link syntax and heading marks never reach a painted surface
    (US-EXPLAINER-VIDEO-R034).
    """
    out = str(text)
    out = out.replace("`", "")
    out = re.sub(r"\*\*(.+?)\*\*", r"\1", out)
    out = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\1", out)
    out = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", out)
    out = re.sub(r"(?m)^#{1,6}\s+", "", out)
    return out.strip()


class BuildError(RuntimeError):
    """A build refusal: the scene source the findings name is the fix."""


# The per-block ceiling (US-EXPLAINER-VIDEO-R052): a painted block carries
# keywords and short phrases, never prose. The audit measures the same
# ceiling on the rendered frames (render_video.py).
BLOCK_WORD_CAP = 24

# The prefix of the resolved-version line pip ends an install with, and the
# words the counted tail spends beside it: "and", the count, "more",
# "packages" (US-EXPLAINER-VIDEO-R052).
SUCCESS_PREFIX = "Successfully installed"
MORE_TAIL_WORDS = 4

# A sentence end: terminal punctuation followed by a break or the end. A
# block reading with several of them is a paragraph, never a keyword card.
SENTENCE_END = re.compile(r"[.!?](?:\s|$)")


def sentence_count(text: str) -> int:
    """How many sentences a painted block reads as: a wall tells by its ends."""
    return len(SENTENCE_END.findall(str(text)))


def cap_block_text(text: str, ceiling: int = BLOCK_WORD_CAP) -> str:
    """The reading text a frame block may carry: the first sentence, capped.

    Derived prose — a README lead, a tagline — never reaches the screen as
    a paragraph: the cap keeps the first sentence and trims it to the
    per-block ceiling at a word boundary (US-EXPLAINER-VIDEO-R052).
    """
    out = " ".join(str(text).split())
    if not out:
        return out
    first = re.split(r"(?<=[.!?])\s+", out)[0]
    words = first.split()
    if len(words) > ceiling:
        first = " ".join(words[:ceiling])
    return first


# The keys whose value is a file's own content, never a painted keyword.
_SVG_CONTENT_KEYS = frozenset({"svg", "detail"})


def scene_text_blocks(data: object) -> list[str]:
    """Every string a scene paints, one per painted block."""
    blocks: list[str] = []
    if isinstance(data, dict):
        for key, value in data.items():
            if key in _SVG_CONTENT_KEYS:
                continue
            blocks += scene_text_blocks(value)
    elif isinstance(data, list):
        for value in data:
            blocks += scene_text_blocks(value)
    elif isinstance(data, str) and data.strip():
        blocks.append(data.strip())
    return blocks


def block_text_findings(manifest: dict) -> list[str]:
    """The build-side walls (R052): a painted block carries keywords, not prose.

    Every string a scene paints is measured against the per-block ceiling;
    a block that runs past the ceiling or reads as a paragraph refuses the
    build naming the scene, so full sentences live in the narration while
    the screen shows the skeleton.
    """
    findings: list[str] = []
    for index, beat in enumerate(manifest.get("beats") or []):
        scene = beat.get("scene") or {}
        kind = scene.get("kind")
        for block in scene_text_blocks(scene.get("data")):
            words = len(block.split())
            sentences = sentence_count(block)
            if words > BLOCK_WORD_CAP or (sentences > 1 and words >= 10):
                detail = (
                    f" across {sentences} sentences" if sentences > 1 else ""
                )
                findings.append(
                    f"scene {index} ({kind}): TEXT_WALL — the block "
                    f"{block[:60]!r} carries {words} words{detail}; the "
                    f"ceiling is {BLOCK_WORD_CAP} words — keep the screen to "
                    "keywords and phrases, the narration to sentences"
                )
    return findings


def run_step(name: str, command: list[str], timings: dict, env: dict | None = None) -> None:
    print(f"== {name}: {' '.join(command[:4])} ...", file=sys.stderr)
    started = time.monotonic()
    result = subprocess.run(command, capture_output=True, text=True, env=env)
    elapsed = time.monotonic() - started
    timings[name + "_seconds"] = round(elapsed, 2)
    if result.returncode != 0:
        sys.stderr.write(result.stderr)
        raise BuildError(f"step {name} failed rc={result.returncode}")
    if result.stderr.strip():
        for line in result.stderr.strip().splitlines()[-2:]:
            print(f"   {line}", file=sys.stderr)


def load_narrate(skill: Path):
    """Load the skill's narrate module once: the driver reuses its readers."""
    spec = importlib.util.spec_from_file_location(
        "skill_narrate", skill / "scripts" / "narrate.py"
    )
    if spec is None or spec.loader is None:
        raise BuildError(f"build_repo_video: cannot load {skill / 'scripts/narrate.py'}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def parse_catalogue(catalogue: Path) -> list[dict]:
    """Every catalogue question with its hop table, in catalogue order."""
    if not catalogue.is_file():
        raise BuildError(f"build_repo_video: the catalogue file does not exist: {catalogue}")
    text = catalogue.read_text(encoding="utf-8")
    chains: list[dict] = []
    for block in re.split(r"(?m)^## ", text)[1:]:
        title = block.splitlines()[0].strip()
        question = title.split("—")[0].strip()
        hops = []
        for line in block.splitlines():
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) >= 5 and re.fullmatch(r"\d+", cells[0]):
                hops.append(
                    {
                        "node": cells[1].strip("`"),
                        "class": cells[2].strip("`"),
                        "contribution": cells[3].strip("`"),
                        "join": cells[4].split("·")[0].strip(),
                    }
                )
        if hops:
            chains.append(
                {
                    "question": question,
                    "title": title.split("—", 1)[1].strip() if "—" in title else title,
                    "hops": hops,
                }
            )
    return chains


def repo_hop(hop: dict, repo: str) -> bool:
    """True when a hop is the repository itself: its name or its own prefix."""
    node = str(hop.get("node") or "")
    return node == repo or node.startswith(repo + "-")


def chain_window_ok(chain: dict, repo: str, cap: int = CHAIN_CAP) -> bool:
    """True when the painted window of this chain satisfies the chain rule.

    The window of at most ``cap`` hops must involve the repository itself as
    a hop and every painted hop must be EXISTS, with at most one INFERRABLE:
    a repository video never paints a missing join or a chain the repository
    is not in.
    """
    window = chain["hops"][:cap]
    if not window:
        return False
    if not any(repo_hop(hop, repo) for hop in window):
        return False
    joins = [str(hop.get("join") or "").upper() for hop in window]
    if any(join not in JOINABLE for join in joins):
        return False
    return joins.count("INFERRABLE") <= 1


def select_chains(catalogue: Path, repo: str, cap: int = CHAIN_CAP) -> list[dict]:
    """The qualifying chains, longest first, each capped at the painted window.

    Successive chain scenes take these chains in order, so a video never
    paints the same chain twice and never paints a gap.
    """
    qualifying = [
        chain for chain in parse_catalogue(catalogue) if chain_window_ok(chain, repo, cap)
    ]
    qualifying.sort(key=lambda chain: (-len(chain["hops"]), chain["question"]))
    return [
        {
            "question": chain["question"],
            "title": chain["title"],
            "hops": chain["hops"][:cap],
        }
        for chain in qualifying
    ]


def install_plumbing(line: str) -> bool:
    """True when an install line is pip plumbing, not a keyword for the frame.

    The links pip looked in and the dependencies it processed along the way
    are the run's plumbing: the terminal carries keywords and phrases
    (R052), so the capture keeps the target package's own lines and the
    final ``Successfully installed`` line, never the plumbing.
    """
    stripped = line.strip()
    return stripped.startswith("Looking in links") or "(from " in stripped


def cap_success_line(line: str, targets: list[str] | None) -> str:
    """The ``Successfully installed`` line kept inside the block ceiling.

    A wide closure lists every resolved package on the one final line,
    and the line alone can run past the ceiling. Past it the frame keeps
    the installed targets' resolved versions and counts the rest, so the
    version on screen is the one the install resolved and the block stays
    keywords and phrases (US-EXPLAINER-VIDEO-R052).
    """
    words = line.split()
    if len(words) <= BLOCK_WORD_CAP:
        return line
    listed = line[len(SUCCESS_PREFIX):].split()
    named: list[str] = []
    if targets:
        wanted = {name.lower() for name in targets}
        named = [pkg for pkg in listed if pkg.split("-")[0].lower() in wanted]
    if not named:
        named = listed
    keep = BLOCK_WORD_CAP - len(SUCCESS_PREFIX.split()) - MORE_TAIL_WORDS
    if len(named) > keep:
        named = named[:keep]
    hidden = len(listed) - len(named)
    out = f"{SUCCESS_PREFIX} {' '.join(named)}"
    if hidden > 0:
        out += f" and {hidden} more packages"
    return out


def trim_install_output(
    lines: list[str], targets: list[str] | None = None
) -> list[str]:
    """The install capture trimmed to its meaningful lines.

    A fresh-environment install prints its steps and ends with the
    ``Successfully installed`` line carrying the version actually published;
    the frame keeps the first meaningful lines of the run plus that final
    line, so the version on screen is the one the install resolved. Pip
    plumbing — the links it looked in, the dependencies it processed along
    the way — falls away, and a wide closure's resolved-version line is
    capped at the installed targets, so the block stays keywords and
    phrases.
    """
    head = [
        line
        for line in lines[:INSTALL_HEAD_LINES]
        if line.strip() and not install_plumbing(line)
    ][:INSTALL_HEAD_LINES]
    tail = next(
        (
            line
            for line in reversed(lines)
            if line.strip().startswith("Successfully installed")
        ),
        None,
    )
    trimmed = list(head)
    if tail is not None and tail not in trimmed:
        trimmed.append(cap_success_line(tail.strip(), targets))
    return trimmed


def install_capture(
    packages: list[str],
    wheelhouse: Path,
    work_dir: Path,
    index: int,
    python_exe: str,
) -> list[str]:
    """Run one install in a fresh empty environment and trim its capture.

    The environment is created empty under the work directory the build
    names and installs offline from the pre-staged wheelhouse, so the frame
    shows a real install with the published version instead of an
    already-satisfied line from the build environment.
    """
    work = Path(work_dir)
    work.mkdir(parents=True, exist_ok=True)
    fresh = work / f"fresh-env-{index:02d}"
    if fresh.exists():
        shutil.rmtree(fresh)
    created = subprocess.run(
        [str(python_exe), "-m", "venv", str(fresh)], capture_output=True, text=True
    )
    if created.returncode != 0:
        raise BuildError(
            f"build_repo_video: the fresh environment could not be created: "
            f"{created.stderr.strip()[-400:]}"
        )
    pip = fresh / "bin" / "pip"
    if not pip.exists():
        pip = fresh / "Scripts" / "pip.exe"
    result = subprocess.run(
        [
            str(pip),
            "install",
            "--disable-pip-version-check",
            "--no-input",
            "--no-index",
            "--find-links",
            str(wheelhouse),
            *packages,
        ],
        capture_output=True,
        text=True,
        timeout=300,
    )
    if result.returncode != 0:
        detail = result.stderr.strip().splitlines()[-1] if result.stderr.strip() else ""
        raise BuildError(
            f"build_repo_video: the fresh environment install failed "
            f"rc={result.returncode} for {packages}: {detail}"
        )
    lines = (result.stdout + result.stderr).strip().splitlines()
    return trim_install_output(lines, packages)


def terminal_data(
    ref: str,
    venv_bin: Path,
    wheelhouse: Path,
    work_dir: Path,
    index: int,
    redact,
    fresh: Path | None = None,
) -> dict:
    """Run the declared command for real and capture its public output lines.

    A non-install command runs its interpreter inside the fresh virtual
    environment the install scene created when the build names one, so a
    command importing the installed package shows its real result instead of
    the build interpreter's failure; a capture carrying a traceback or an
    error line refuses the build naming the scene (US-EXPLAINER-VIDEO-R031).
    """
    argv = shlex.split(ref)
    if argv and argv[0] in ("pip", "pip3") and len(argv) > 1 and argv[1] == "install":
        lines = install_capture(argv[2:], wheelhouse, work_dir, index, sys.executable)
        return {"command": ref, "output": [redact(line) for line in lines]}
    if argv and argv[0] in ("python", "python3", "pip"):
        runner = (
            fresh / argv[0]
            if fresh is not None and (fresh / argv[0]).exists()
            else venv_bin / argv[0]
        )
        argv[0] = str(runner)
    result = subprocess.run(
        argv, capture_output=True, text=True, timeout=120, cwd=str(work_dir)
    )
    lines = (result.stdout + result.stderr).strip().splitlines()
    for line in lines:
        if ERROR_CAPTURE.search(line):
            raise BuildError(
                f"build_repo_video: the terminal scene {ref!r} captured an error "
                f"({line.strip()[:120]}); an error never reaches a frame — fix "
                "the command or the scene source"
            )
    if not lines:
        lines = ["(the command printed nothing)"]
    return {"command": ref, "output": [redact(line) for line in lines[:8]]}


def resolve_scene(
    kind: str,
    ref: str,
    beat: dict,
    repo: Path,
    narrate,
    wheelhouse: Path,
    work_dir: Path,
    repo_name: str,
    install_index: int,
    tagline: str = "",
    fresh: Path | None = None,
) -> dict:
    """Resolve one declared scene ref into the data the template paints."""
    if kind == "title":
        return {}
    if kind == "quote":
        return {"text": beat["text"]}
    if kind == "diagram":
        svg_path = repo / ref
        svg_text = svg_path.read_text(encoding="utf-8")
        scene_decl = beat.get("scene") or {}
        light = [str(item) for item in (scene_decl.get("light") or [])]
        data = {
            "svg": svg_text,
            "labels": [ref],
            # The zoom lands on the part the sentence names (R019): the
            # sentence's declared labels when the sheet paints them, else the
            # labels whose words the narration shares.
            "focus": narrate.svg_light_labels(svg_text, light)
            or narrate.svg_focus_labels(svg_text, str(beat.get("text") or "")),
            # R043: the parts of this visual the sentence talks through; the
            # scene persists across the act and these stay at full paint.
            "light": light,
        }
        # R049: a declared detail sheet is the deep-dive diagram the camera
        # zooms into for the part this sentence names. The detail resolves to
        # a leaf SVG — never a nested scene — so a zoom never passes two
        # levels; the template animates the overview in and out around it.
        detail_ref = scene_decl.get("detail")
        if detail_ref:
            detail_path = repo / str(detail_ref)
            data["detail"] = detail_path.read_text(encoding="utf-8")
            data["detail_ref"] = str(detail_ref)
        return data
    if kind == "code":
        # The repository video is conceptual (R039): a code excerpt paints
        # source where a viewer needs an explanation, so the kind refuses.
        raise BuildError(
            f"build_repo_video: CODE_SCENE_IN_VIDEO — sentence declares a code "
            f"scene ({ref!r}); the video is conceptual, paint the concept as a "
            "diagram, quote, stat, chain, canopy or terminal scene"
        )
    if kind == "stat":
        counts = narrate.repo_spec_counts(repo)
        top = sorted(
            counts["families"], key=lambda item: item["rows"], reverse=True
        )[:3]
        stats = [{"label": "spec rows", "value": counts["total_rows"]}]
        stats += [{"label": item["family"], "value": item["rows"]} for item in top]
        return {"stats": stats}
    if kind == "terminal":
        # R052: a terminal scene carries its install command and nothing
        # else — an import or a REPL excerpt is code on screen, refused.
        argv = shlex.split(ref)
        is_install = (
            bool(argv)
            and argv[0] in ("pip", "pip3")
            and len(argv) > 1
            and argv[1] == "install"
        )
        if not is_install:
            raise BuildError(
                f"build_repo_video: the terminal scene {ref!r} is TEXT_WALL — "
                "a terminal scene carries only its install command, never an "
                "import or a REPL excerpt; the film ends with pip install"
            )
        return terminal_data(
            ref,
            Path(sys.executable).parent,
            wheelhouse,
            work_dir,
            install_index,
            narrate.redact_local_paths,
            fresh,
        )
    if kind == "canopy":
        counts = narrate.repo_spec_counts(repo)
        return {
            "card": {
                "repo": repo_name,
                # A card paints reading text: the markdown marks never
                # reach the painted surface (R034).
                "description": cap_block_text(
                    strip_markdown(narrate.repo_readme_lead(repo))
                ),
                "families": sorted(
                    counts["families"], key=lambda item: item["rows"], reverse=True
                )[:4],
            }
        }
    if kind == "endcard":
        # The end card is a composed card: the repository name, its one-line
        # purpose and the entry links as large text with icons (R021), never
        # two empty boxes with the same icon.
        return {
            "repo": repo_name,
            "purpose": cap_block_text(strip_markdown(tagline)),
            "links": [
                {
                    "label": "repository",
                    "href": f"Knuckles-Team/{repo_name}",
                    "icon": "github",
                },
                {
                    "label": "spec tree",
                    "href": f"Knuckles-Team/{repo_name}/tree/main/specs",
                    "icon": "github",
                },
                {
                    "label": "pages",
                    "href": f"https://knuckles-team.github.io/{repo_name}/",
                    "icon": "pages",
                },
                {
                    "label": "org",
                    "href": "https://github.com/Knuckles-Team",
                    "icon": "org",
                },
            ],
        }
    raise BuildError(f"build_repo_video: unknown scene kind {kind!r}")


def build_manifest(
    repo: Path,
    script: dict,
    beats: dict,
    narrate,
    tokens: dict,
    catalogue: Path | None,
    wheelhouse: Path,
    work_dir: Path,
    repo_name: str,
) -> tuple[dict, list[str]]:
    """One beat per sentence, every declared scene resolved from the repository.

    The committed scene source (`docs/video/scene.json`) supplies the palette
    and the optional tagline the manifest carries (R033), so the brand the
    repository commits is the brand that renders. A chain beat paints the
    catalogue chain its sentence declares when that chain qualifies (R035);
    only a declared chain that does not qualify falls back to the longest
    qualifying chain, and a chain beat with no unused qualifying chain is
    dropped and repainted as its own sentence. Returns the manifest and the
    refs of the dropped chain scenes.
    """
    scene_file = repo / "docs" / "video" / "scene.json"
    scene_source: dict = {}
    if scene_file.is_file():
        scene_source = json.loads(scene_file.read_text(encoding="utf-8"))
    tagline = cap_block_text(
        strip_markdown(
            str(scene_source.get("tagline") or "") or narrate.repo_readme_lead(repo)
        )
    )
    # R051: the repository's brand mark wears the film. The logo the scene
    # source names rides the manifest as a data URI, so the template paints
    # it on the title, the end card and the quiet corner without a fetch.
    logo_ref = str(scene_source.get("logo") or "").strip()
    logo_uri: str | None = None
    if logo_ref:
        logo_path = repo / logo_ref
        mime = (
            "image/svg+xml"
            if logo_ref.lower().endswith(".svg")
            else "image/png"
        )
        logo_uri = (
            f"data:{mime};base64,"
            + base64.b64encode(logo_path.read_bytes()).decode("ascii")
        )
    manifest = {
        "title": script["topic"],
        "tagline": tagline,
        "tokens": tokens,
        "palette": scene_source.get("palette") or None,
        "logo": logo_uri,
        "repo": repo_name,
        "duration": round(beats["duration"] + 1.0, 4),
        "beats": [],
    }
    chains = select_chains(catalogue, repo_name) if catalogue else []
    declared = {
        chain["question"]: chain
        for chain in (parse_catalogue(catalogue) if catalogue else [])
        if chain_window_ok(chain, repo_name)
    }
    chain_queue = list(chains)
    install_index = 0
    last_install = 0
    dropped: list[str] = []
    substituted: list[dict] = []
    for beat in beats["sentences"]:
        scene = beat["scene"]
        kind = scene["kind"]
        entry = dict(beat)
        if kind == "chain":
            ref = str(scene.get("ref") or "")
            declared_id = ref.split(":", 1)[1] if ref.startswith("catalogue:") else ""
            chosen = declared.pop(declared_id, None) if declared_id else None
            if chosen is not None:
                # A painted declared chain leaves the queue: successive chain
                # scenes never paint the same chain twice.
                chain_queue = [
                    item for item in chain_queue
                    if item["question"] != chosen["question"]
                ]
            if chosen is None and chain_queue:
                chosen = chain_queue.pop(0)
                if declared_id:
                    substituted.append(
                        {"declared": declared_id, "painted": chosen["question"]}
                    )
            if chosen is None:
                dropped.append(ref)
                kind = "quote"
                data = {"text": beat.get("text") or ""}
            else:
                data = {
                    "question": chosen["question"],
                    "title": chosen["title"],
                    "hops": chosen["hops"][:CHAIN_CAP],
                }
        else:
            if kind == "terminal":
                is_install = scene["ref"].startswith(("pip install", "pip3 install"))
                if is_install:
                    install_index += 1
                    last_install = install_index
                data = resolve_scene(
                    kind, scene["ref"], beat, repo, narrate, wheelhouse, work_dir,
                    repo_name, install_index, tagline,
                    fresh=(
                        None
                        if is_install or not last_install
                        else work_dir / f"fresh-env-{last_install:02d}"
                    ),
                )
            else:
                data = resolve_scene(
                    kind, scene["ref"], beat, repo, narrate, wheelhouse, work_dir,
                    repo_name, install_index, tagline,
                )
        entry["scene"] = {"kind": kind, "data": data}
        manifest["beats"].append(entry)
    reused = visual_reuse_findings(manifest)
    if reused:
        raise BuildError("build_repo_video: " + "; ".join(reused))
    drilled = drill_repetition_findings(manifest)
    if drilled:
        raise BuildError("build_repo_video: " + "; ".join(drilled))
    walled = block_text_findings(manifest)
    if walled:
        raise BuildError("build_repo_video: " + "; ".join(walled))
    manifest["chain_substitutions"] = substituted
    return manifest, dropped


def visual_reuse_findings(manifest: dict) -> list[str]:
    """Refuse a diagram visual painted under two acts (R043).

    A visual owns one contiguous run of beats: consecutive diagram beats
    sharing it persist the same scene while the narration walks through it.
    The same visual under two separate runs means two concepts share one
    picture, which the viewer reads as a repeated slide.
    """
    runs: list[tuple[str, int, int]] = []
    current: str | None = None
    start = 0
    beats = manifest["beats"]
    for index, beat in enumerate(beats):
        scene = beat["scene"]
        key = (
            str(scene["data"].get("svg") or "")
            if scene["kind"] == "diagram"
            else None
        )
        if key is not None and key == current:
            continue
        if current is not None:
            runs.append((current, start, index - 1))
        current = key
        start = index
    if current is not None:
        runs.append((current, start, len(beats) - 1))
    spans: dict[str, list[tuple[int, int]]] = {}
    for key, first, last in runs:
        spans.setdefault(key, []).append((first, last))
    findings = []
    for key, where in spans.items():
        if len(where) > 1:
            other = ", ".join(f"beats {a}-{b}" for a, b in where)
            findings.append(
                f"VISUAL_REUSED: one visual paints {other}; every act owns "
                f"its own picture"
            )
    return findings


def drill_repetition_findings(manifest: dict) -> list[str]:
    """Refuse a second drill-in on the same map (R049).

    A drill is a maximal contiguous run of beats that declare a detail
    sheet under one overview. Every picture is seen once and the overview
    returns only as its own drill's zoom-out, so a second drill-in under
    the same overview would paint the same sheet twice in one act: the
    build refuses it and names the visual.
    """
    order: list[str] = []
    flags: dict[str, list[bool]] = {}
    labels: dict[str, str] = {}
    for beat in manifest.get("beats") or []:
        scene = beat.get("scene")
        if not isinstance(scene, dict) or scene.get("kind") != "diagram":
            continue
        data = scene.get("data") if isinstance(scene.get("data"), dict) else {}
        key = str(data.get("svg") or "")
        if key not in flags:
            order.append(key)
            flags[key] = []
            declared = data.get("labels") or []
            labels[key] = str(declared[0]) if declared else key[:40]
        flags[key].append(bool(data.get("detail")))
    findings: list[str] = []
    for key in order:
        blocks = 0
        previous = False
        for flagged in flags[key]:
            if flagged and not previous:
                blocks += 1
            previous = flagged
        if blocks > 1:
            findings.append(
                f"DRILL_REPEATED: the visual {labels[key]!r} drills {blocks} "
                "times; every picture is seen once and the overview returns "
                "only as its own drill's zoom-out"
            )
    return findings


def gate_claims(repo: Path, manifest: dict, narrate) -> None:
    """Refuse the build on any on-screen number the repository no longer supports."""
    findings = narrate.video_claim_findings(repo, manifest)
    if findings:
        for finding in findings:
            print(f"build_repo_video: {finding}", file=sys.stderr)
        raise BuildError(
            "build_repo_video: the build refuses on stale claims; fix the "
            "scenes the findings name before the audit"
        )


def gate_content(script: dict, narrate) -> None:
    """Refuse the committed narration source before a word is synthesized.

    The content gates (R044-R046) check the committed sentences themselves:
    no lazy enumerators, every concept act closes with its plain summary,
    every declared term has its on-ramp. A refusal names the sentences to
    fix, so the repository's source stays the single fix surface.
    """
    findings = (
        narrate.lazy_enumerator_findings(script)
        + narrate.summary_findings(script)
        + narrate.term_onramp_findings(script)
        + narrate.term_helper_findings(script)
    )
    if findings:
        for finding in findings:
            print(f"build_repo_video: {finding}", file=sys.stderr)
        raise BuildError(
            "build_repo_video: the build refuses the committed narration "
            "source; fix the sentences the findings name"
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo-name", required=True)
    parser.add_argument("--repo-dir", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--skill-dir", required=True)
    parser.add_argument("--tokens-dir", required=True)
    parser.add_argument("--catalogue")
    parser.add_argument("--wheelhouse")
    parser.add_argument("--work-dir", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--voices", required=True)
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--stills", type=int, default=6)
    args = parser.parse_args(argv)

    skill = Path(args.skill_dir)
    repo = Path(args.repo_dir)
    out = Path(args.out_dir)
    work = Path(args.work_dir)
    out.mkdir(parents=True, exist_ok=True)
    assets = out / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    wheelhouse = Path(args.wheelhouse) if args.wheelhouse else work / "wheelhouse"
    if not wheelhouse.is_dir():
        raise BuildError(f"build_repo_video: the wheelhouse directory is missing: {wheelhouse}")
    py = sys.executable

    # 1. scene page from the skill's repository template.
    shutil.copyfile(skill / "references/templates/repo_scene.html", out / "scene.html")
    narrate = load_narrate(skill)

    # 1b. the committed narration source passes its content gates before a
    # single word is synthesized (R044-R046).
    script = json.loads((repo / "docs/video/script.json").read_text(encoding="utf-8"))
    gate_content(script, narrate)

    timings: dict = {"repo": args.repo_name, "jobs": args.jobs}
    overall_start = time.monotonic()

    # 2. narration + measured beat table (local engine, scenes required).
    run_step(
        "narrate",
        [
            py,
            str(skill / "scripts" / "narrate.py"),
            "--script",
            str(repo / "docs/video/script.json"),
            "--out-dir",
            str(assets),
            "--engine",
            "local",
            "--engine-model",
            args.model,
            "--engine-voices",
            args.voices,
        ],
        timings,
    )

    beats = json.loads((assets / "beats.json").read_text(encoding="utf-8"))
    video_duration = round(beats["duration"] + 1.0, 4)

    # 3. manifest: tokens from the installed design-token package, one beat
    # per sentence, every declared scene resolved from the repository.
    catalogue = Path(args.catalogue) if args.catalogue else None
    scene_file = repo / "docs" / "video" / "scene.json"
    theme = "light"
    if scene_file.is_file():
        theme = str(
            json.loads(scene_file.read_text(encoding="utf-8")).get("theme") or "light"
        )
    manifest, dropped = build_manifest(
        repo, script, beats, narrate,
        narrate.design_tokens(Path(args.tokens_dir), theme),
        catalogue, wheelhouse, work, args.repo_name,
    )
    gate_claims(repo, manifest, narrate)
    (out / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    # 4. mix: narration through the pace chain over the seeded bed.
    first_use = next(
        (s["start"] for s in beats["sentences"] if s.get("beat") == "use"),
        beats["sentences"][0]["start"],
    )
    last = beats["sentences"][-1]["start"]
    events = [
        {"kind": "whoosh", "t": 0.2},
        {"kind": "chime", "t": round(first_use, 3)},
        {"kind": "chime", "t": round(last, 3)},
    ]
    (assets / "events.json").write_text(
        json.dumps(events, indent=2) + "\n", encoding="utf-8"
    )
    # The music breathes with the narration: every sentence start is a beat
    # anchor the bed swells on, so the bed moves with the story (R047).
    anchors = [round(s["start"], 3) for s in beats["sentences"]]
    (assets / "anchors.json").write_text(
        json.dumps({"anchors": anchors}, indent=2) + "\n", encoding="utf-8"
    )
    run_step(
        "mix",
        [
            py,
            str(skill / "scripts" / "mix_audio.py"),
            "--vo",
            str(assets / "narration.wav"),
            "--beats",
            str(assets / "beats.json"),
            "--events",
            str(assets / "events.json"),
            "--anchors",
            str(assets / "anchors.json"),
            "--duration",
            str(video_duration),
            "--out",
            str(assets / "mix.wav"),
        ],
        timings,
    )

    # 5. audit contact sheet: one still per sentence, sampled late in the
    # scene span so the reveal is complete (midpoints catch slow typers
    # mid-keystroke), before the full render.
    audit_times = ",".join(
        f"{round(s['start'] + 0.85 * (s['end'] - s['start']), 2)}"
        for s in beats["sentences"]
    )
    run_step(
        "audit",
        [
            py,
            str(skill / "scripts" / "render_video.py"),
            "--html",
            str(out / "scene.html"),
            "--audit",
            audit_times,
            "--out",
            str(out / "audit.jpg"),
        ],
        timings,
    )

    # 6. master render: 1920x1080, 30 fps, H.264 + AAC, parallel capture.
    run_step(
        "render",
        [
            py,
            str(skill / "scripts" / "render_video.py"),
            "--html",
            str(out / "scene.html"),
            "--audio",
            str(assets / "mix.wav"),
            "--duration",
            str(video_duration),
            "--jobs",
            str(args.jobs),
            "--out",
            str(out / "final.mp4"),
        ],
        timings,
    )

    # 7. poster: the frame that carries the title card.
    run_step(
        "poster",
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-ss",
            "2.5",
            "-i",
            str(out / "final.mp4"),
            "-frames:v",
            "1",
            str(out / "poster.png"),
        ],
        timings,
    )

    # 8. report stills: one per distinct scene kind, sampled late in the
    # beat so the reveal is complete.
    stills_dir = out / "stills"
    stills_dir.mkdir(parents=True, exist_ok=True)
    picked: list[tuple[str, float]] = []
    for kind in STILL_KINDS:
        for beat in manifest["beats"]:
            if beat["scene"]["kind"] == kind:
                picked.append(
                    (
                        kind,
                        round(
                            beat["start"] + 0.85 * (beat["end"] - beat["start"]),
                            2,
                        ),
                    )
                )
                break
        if len(picked) >= args.stills:
            break
    for index, (kind, moment) in enumerate(picked):
        run_step(
            f"still_{index + 1}_{kind}",
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-ss",
                str(moment),
                "-i",
                str(out / "final.mp4"),
                "-frames:v",
                "1",
                str(stills_dir / f"{index + 1:02d}-{kind}.png"),
            ],
            timings,
        )

    timings["total_seconds"] = round(time.monotonic() - overall_start, 2)
    timings["video_duration"] = video_duration
    timings["beats_duration"] = beats["duration"]
    timings["chain_scenes"] = [
        beat["scene"]["data"].get("question")
        for beat in manifest["beats"]
        if beat["scene"]["kind"] == "chain"
    ]
    timings["dropped_chain_scenes"] = dropped
    timings["chain_substitutions"] = manifest.get("chain_substitutions") or []
    final = out / "final.mp4"
    timings["video_bytes"] = final.stat().st_size
    timings["kinds"] = sorted({beat["scene"]["kind"] for beat in manifest["beats"]})
    (out / "measurements.json").write_text(
        json.dumps(timings, indent=2) + "\n", encoding="utf-8"
    )
    print(f"done {args.repo_name}: {final}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BuildError as exc:
        print(f"build_repo_video: {exc}", file=sys.stderr)
        sys.exit(1)