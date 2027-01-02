#!/usr/bin/env python3
"""Measure a world film the way a viewer meets it, before it is rendered.

    film_gates.py --project <folder> [--jobs 4]

The film is sampled from its first to its last second. The findings are about
what a person sees: text that is too small or too much, pictures that stand
still, pictures without drawn things, neighbours that are the same picture with
other words, weak contrast, text under the caption, and words that belong to a
machine. They are also about what is drawn: text over the edge of its box, text
or faces behind other things, things that float beside a hand, and figures that
hold one pose. A passing run writes `gates.json`, which the master render asks for.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import narrate
import page_audit
import render_video
import world_film

MIN_TEXT = 32.0
MIN_CAPTION = 40.0
MAX_WORDS = 14  # distinct words beside the caption
READ_RATE = 6.0  # words a second that a viewer skims on a real screen
SETTLED = 1.0  # a shorter look is a passage, not a text to read
STEP = 0.25
MAX_STILL = 4.0
MAX_STILL_SHARE = 0.20
MOVED_LEVELS = 7  # of 255; less is film grain or the breathing of the camera
MOVED_SHARE = 0.006  # leaves that sway and a person who breathes stay below
MIN_INK = 0.40
MIN_CHANGE = 9.0
MIN_CONTRAST = 3.0  # large text, WCAG AA; nothing smaller than 32 px passes
MAX_COVERED = 0.6  # a shorter overlap is something that flies past
MAX_LOOSE = 1.2  # a thing beside a hand for longer belongs in the hand
MAX_POSE = 8.0
SAME_POSE = 30.0  # a hand moves in px; a look, a mood and a lean are scaled to match
MAX_CUT = 1.0  # seconds a still thing may be cut by the edge of the picture
MAX_STEP = 10  # pixels between two samples; more is a movement
SMALL = (240, 135)
CELLS = (32, 18)

MACHINE = (
    ("a path", re.compile(r"(?:^|[\s\"'(])(?:~|\.{1,2})?/(?:[\w.-]+/)+[\w.-]*")),
    ("a file name", re.compile(r"\b[\w-]+\.(?:py|rs|md|json|ya?ml|toml|tsx?|js|sh|svg)\b")),
    ("a tool name", re.compile(r"\b[a-z]+(?:_[a-z0-9]+)+\b")),
    ("a requirement row", re.compile(r"\b[A-Z][A-Z0-9]+(?:-[A-Z0-9]+)+\b")),
    ("an id", re.compile(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{8,}\b")),
    ("an address", re.compile(r"https?://|\b\d{1,3}(?:\.\d{1,3}){3}\b|\blocalhost\b")),
)

PROBE = r"""(t) => {
  window.renderAtTime(t);
  const svg = document.querySelector('svg');
  // places in the document, so that parallel pages give a text the same name
  const all = Array.from(svg.querySelectorAll('text, image')); const id = (n) => all.indexOf(n);
  const opacity = (n) => { let o = 1; for (; n && n !== svg; n = n.parentNode) {
    if (n.style.display === 'none') return 0; const a = n.getAttribute('opacity'); if (a !== null) o *= Number(a); } return o; };
  const seen = (n, r, own = n) => [0.12, 0.5, 0.88].some((k) => {
    const x = r.left + r.width * k, y = r.top + r.height * 0.5;
    if (x < 0 || y < 0 || x >= 1920 || y >= 1080) return false;
    for (const top of document.elementsFromPoint(x, y)) {
      if (own.contains(top)) return true;
      if (top.closest('[data-light]')) continue;
      if (opacity(top) > 0.8) return false;
    } return false; });
  const scale = (n) => { const m = n.getScreenCTM(); return Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)); };
  const inside = (r) => { const w = Math.min(r.right, 1920) - Math.max(r.left, 0), h = Math.min(r.bottom, 1080) - Math.max(r.top, 0);
    return w > 0 && h > 0 ? (w * h) / (r.width * r.height) : 0; };
  const out = { t, texts: [], screens: [], caption: null, over: [], covered: [], faces: [], loose: [], rigs: [], cut: [], tight: [] };
  // the topmost solid things at a point, without light and without the caption
  const stack = (x, y) => x < 0 || y < 0 || x >= 1920 || y >= 1080 ? [] : document.elementsFromPoint(x, y)
    .filter((e) => svg.contains(e) && e !== svg && !e.closest('[data-light]') && !e.closest('#caption') && opacity(e) > 0.8);
  // what the edge of the picture cuts, when more than half of it is left; a figure may end at its waist
  const cut = (n, name, sides = 'lrtb') => {
    const r = n.getBoundingClientRect(), share = inside(r), at = (k, l) => [Math.max(r.left, 0) + k * (Math.min(r.right, 1920) - Math.max(r.left, 0)), Math.max(r.top, 0) + l * (Math.min(r.bottom, 1080) - Math.max(r.top, 0))];
    if (share <= 0.5 || share >= 1) return;
    const over = { l: -r.left / r.width, r: (r.right - 1920) / r.width, t: -r.top / r.height, b: (r.bottom - 1080) / r.height };
    if (!Array.from(sides).some((s) => over[s] > 0.04)) return;
    if ([[0.3, 0.5], [0.5, 0.5], [0.7, 0.5], [0.5, 0.3]].some(([k, l]) => { const top = stack(...at(k, l))[0]; return top && n.contains(top); })) out.cut.push([name, Math.round(r.left), Math.round(r.top)]);
  };
  // the smallest shape of the same group around the middle of a text is its box
  const overEdge = (n, AIR = 1) => {
    const b = n.getBBox(), px = Number(n.getAttribute('font-size')), x = b.x + b.width / 2;
    const base = Number(n.getAttribute('y') || 0), top = base - px * 0.72, y = (base + top) / 2; let best = null;
    for (const s of n.parentNode.children) {
      if (!/^(rect|path|circle|ellipse)$/.test(s.tagName) || opacity(s) < 0.8 || s.getAttribute('fill') === 'none') continue;
      let c = s.getBBox(); const m = s.transform.baseVal.consolidate();
      if (m) c = { x: c.x * m.matrix.a + m.matrix.e, y: c.y * m.matrix.d + m.matrix.f, width: c.width * m.matrix.a, height: c.height * m.matrix.d };
      if (x < c.x || x > c.x + c.width || y < c.y || y > c.y + c.height) continue;
      if (!best || c.width * c.height < best.width * best.height) best = c;
    }
    return best && Math.max(best.x - b.x, b.x + b.width - best.x - best.width, best.y - top, base - best.y - best.height) > AIR;
  };
  for (const n of svg.querySelectorAll('text')) {
    if (!n.textContent.trim() || opacity(n) < 0.35) continue;
    const own = n.closest('#caption') !== null; if (!own) cut(n, n.textContent);
    const r = n.getBoundingClientRect(); if (inside(r) < 0.6) continue;
    if (!own) { // before the texts that nobody can read are dropped: a cut word is often mostly hidden
      const spots = [0.06, 0.17, 0.28, 0.39, 0.5, 0.61, 0.72, 0.83, 0.94].map((k) => stack(r.left + r.width * k, r.top + r.height * 0.5)).filter((s) => s.some((e) => n.contains(e)));
      const clear = spots.filter((s) => n.contains(s[0])).length; if (clear && clear < spots.length) out.covered.push([id(n), n.textContent]);
    }
    if (!seen(n, r)) continue;
    if (!own) {
      if (!n.hasAttribute('data-screen') && overEdge(n)) out.over.push([id(n), n.textContent]);
      if (n.closest('[data-sign]') && overEdge(n, -0.35 * Number(n.getAttribute('font-size')))) out.tight.push([id(n), n.textContent]);
    }
    out.texts.push({ id: own ? 0 : id(n), text: n.textContent, px: Number(n.getAttribute('font-size')) * scale(n),
      box: [r.left, r.top, r.right, r.bottom], caption: own, screen: n.hasAttribute('data-screen') });
  }
  const box = document.querySelector('#caption rect').getBoundingClientRect();
  if (opacity(document.querySelector('#caption')) > 0.5) out.caption = [box.left, box.top, box.right, box.bottom];
  for (const n of svg.querySelectorAll('image[data-smallest]')) {
    if (opacity(n) < 0.35) continue; const mask = n.closest('[clip-path]') || n; const r = mask.getBoundingClientRect();
    if (!seen(n, r, mask)) continue;
    out.screens.push({ id: id(n), name: n.getAttribute('href'), px: Number(n.dataset.smallest) * scale(n), words: Number(n.dataset.words) });
  }
  const things = Array.from(svg.querySelectorAll('[data-thing]')).filter((n) => opacity(n) > 0.5);
  things.forEach((n, i) => n.dataset.thing !== 'screen' && cut(n, `${n.dataset.thing} ${i + 1}`));
  svg.querySelectorAll('[data-rig]').forEach((n, i) => { const body = n.querySelector('[data-body]') || n; if (opacity(n) > 0.5) cut(body, `${n.dataset.rig} ${i + 1}`, 'lrt'); });
  Array.from(svg.querySelectorAll('[data-rig]')).forEach((rig, i) => {
    const face = rig.querySelector('[data-face]'), name = `${rig.dataset.rig} ${i + 1}`; if (!face || opacity(face) < 0.5) return;
    const f = face.getBoundingClientRect(); if (inside(f) < 0.5 || f.width < 24) return;
    const tops = [[0.5, 0.5], [0.3, 0.42], [0.7, 0.42], [0.5, 0.72], [0.12, 0.5], [0.9, 0.5]].map(([a, b]) => stack(f.left + f.width * a, f.top + f.height * b));
    if (!tops.some((s) => s.includes(face))) return;
    const over = tops.map((s) => s.slice(0, Math.max(0, s.indexOf(face))).map((e) => e.closest('[data-thing], [data-limb]')).find(Boolean)).find(Boolean);
    if (over) out.faces.push([name, over.dataset.thing || 'arm']);
    out.rigs.push([name, (rig.dataset.pose || '').split(',').map(Number)]);
    const b = rig.getBoundingClientRect(), pad = f.width * 0.35;
    for (const n of things) {
      if (!['page', 'letter', 'phone'].includes(n.dataset.thing) || n.closest('[data-held], [data-rest]')) continue;
      const q = n.getBoundingClientRect(); if (inside(q) < 0.5) continue;
      if (q.right > b.left - pad && q.left < b.right + pad && q.bottom > b.top - pad && q.top < b.bottom + pad) out.loose.push([name, n.dataset.thing]);
    }
  });
  return out;
}"""
LOOK = """([t, caption, words]) => {
  window.renderAtTime(t);
  if (!caption) { window.holdBreath(); window.renderAtTime(t); }
  document.querySelector('#caption').style.visibility = caption ? '' : 'hidden';
  document.querySelector('svg').classList.toggle('mute', !words);
}"""


# -- what the samples say ------------------------------------------------------
def runs(samples: list[dict], keys) -> dict:
    """The longest time each key stays, and when that run began."""
    best: dict = {}
    open_runs: dict = {}
    for sample in samples:
        now = {k: v for k, v in keys(sample)}
        for key in list(open_runs):
            if key not in now:
                del open_runs[key]
        for key, value in now.items():
            start = open_runs.setdefault(key, sample["t"])
            length = sample["t"] - start + STEP
            if length > best.get(key, (0.0, 0.0, None))[0]:
                best[key] = (length, start, value)
    return best


def size_findings(samples: list[dict]) -> list[str]:
    def small(sample):
        for text in sample["texts"]:
            floor = MIN_CAPTION if text["caption"] else MIN_TEXT
            if text["px"] < floor - 0.5:
                yield (text["id"], text["text"]), (text["text"], text["px"])
        for s in sample["screens"]:
            if s["px"] < MIN_TEXT - 0.5:
                yield ("screen", s["id"]), (s["name"], s["px"])

    return [
        f"TEXT_TOO_SMALL: {value[0]!r} at {start:.1f} s: {value[1]:.0f} px for {length:.1f} s"
        for length, start, value in runs(samples, small).values()
        if length > SETTLED
    ]


def word_findings(samples: list[dict]) -> list[str]:
    def many(sample):
        words = {
            w
            for text in sample["texts"]
            if not text["caption"] and not text["screen"]
            for w in re.findall(r"[a-z0-9']+", text["text"].lower())
        }
        if len(words) > MAX_WORDS:
            yield "words", (len(words), " ".join(sorted(words)))

    out = [
        f"TOO_MANY_WORDS: {value[0]} words beside the caption from {start:.1f} s: {value[1]}"
        for length, start, value in runs(samples, many).values()
        if length > SETTLED
    ]
    shown = runs(samples, lambda s: [(x["id"], (x["name"], x["words"])) for x in s["screens"]])
    for length, start, (name, words) in shown.values():
        if length < words / READ_RATE:
            out.append(
                f"SCREEN_TOO_SHORT: {name} at {start:.1f} s: {words} words in {length:.1f} s"
            )
    return out


def caption_findings(samples: list[dict]) -> list[str]:
    def under(sample):
        c = sample["caption"]
        for text in sample["texts"] if c else []:
            b = text["box"]
            if not text["caption"] and min(b[2], c[2]) - max(b[0], c[0]) > 4 and (
                min(b[3], c[3]) - max(b[1], c[1]) > 4
            ):
                yield text["id"], text["text"]

    return [
        f"UNDER_CAPTION: {value!r} at {start:.1f} s"
        for length, start, value in runs(samples, under).values()
        if length > SETTLED
    ]


def drawing_findings(samples: list[dict]) -> list[str]:
    """Faults of the drawing that a viewer sees as carelessness."""
    kinds = (
        ("TEXT_OVER_EDGE", "over", "runs over the edge of its box", MAX_COVERED),
        ("SIGN_TIGHT", "tight", "stands at the edge of its sign", MAX_COVERED),
        ("TEXT_COVERED", "covered", "is partly behind another thing", MAX_COVERED),
        ("FACE_COVERED", "faces", "stands in front of the face", MAX_COVERED),
        ("FLOATS_BESIDE", "loose", "floats beside the figure instead of in its hand", MAX_LOOSE),
    )
    out = []
    for code, field, what, limit in kinds:
        seen = runs(samples, lambda s, field=field: [(tuple(x), x) for x in s.get(field, [])])
        for length, start, (who, name) in seen.values():
            if length > limit:
                of = f" of {who}" if field in ("faces", "loose") else ""
                out.append(f"{code}: {name!r}{of} {what}, {length:.1f} s from {start:.1f} s")
    return out + pose_findings(samples) + cut_findings(samples)


def cut_findings(samples: list[dict]) -> list[str]:
    """What stands still at the edge of the picture is whole or nearly gone."""
    began: dict = {}
    worst: dict = {}
    for sample in samples:
        now = {name: (x, y) for name, x, y in sample.get("cut", [])}
        began = {name: value for name, value in began.items() if name in now}
        for name, place in now.items():
            start, last = began.get(name, (sample["t"], place))
            if max(abs(a - b) for a, b in zip(last, place, strict=True)) > MAX_STEP:
                start = sample["t"]  # it walks in or out, or the camera travels
            began[name] = (start, place)
            if sample["t"] - start > max(MAX_CUT, worst.get(name, (0, 0))[0]):
                worst[name] = (sample["t"] - start, start)
    return [
        f"CUT_BY_EDGE: {name!r} stands cut by the edge, {length:.1f} s from {start:.1f} s"
        for name, (length, start) in worst.items()
    ]


def pose_findings(samples: list[dict]) -> list[str]:
    """A figure that is seen for long must do something."""
    first: dict = {}
    worst: dict = {}
    for sample in samples:
        now = dict(sample.get("rigs", []))
        for name in list(first):
            if name not in now:
                del first[name]
        for name, pose in now.items():
            began, anchor = first.setdefault(name, (sample["t"], pose))
            if any(abs(a - b) > SAME_POSE for a, b in zip(anchor, pose, strict=True)):
                first[name] = (sample["t"], pose)
            elif sample["t"] - began > max(MAX_POSE, worst.get(name, (0, 0))[0]):
                worst[name] = (sample["t"] - began, began)
    return [
        f"SAME_POSE: {name} holds one pose for {length:.1f} s from {start:.1f} s"
        for name, (length, start) in worst.items()
    ]


def machine_findings(texts: Iterable[str], allowed: Iterable[str] = ()) -> list[str]:
    """Words of a machine that a viewer can do nothing with."""
    allowed = set(allowed)
    internal = tuple(name.lower() for name in page_audit.INTERNAL_TOOL_NAMES)
    out = []
    for text in sorted(set(texts)):
        if any(text and a.startswith(text) for a in allowed):
            continue
        for what, pattern in MACHINE:
            if pattern.search(text):
                out.append(f"MACHINE_WORDS: {text!r} shows {what}")
                break
        else:
            if any(name in text.lower() for name in internal):
                out.append(f"MACHINE_WORDS: {text!r} names an internal tool")
    return out


# -- what the pictures say -----------------------------------------------------
def moved(a, b) -> float:
    """The share of the picture that changed. Small pictures swallow drift."""
    from PIL import ImageChops

    diff = ImageChops.difference(a, b).convert("L").point(
        lambda v: 255 if v > MOVED_LEVELS else 0
    )
    return diff.histogram()[255] / (diff.width * diff.height)


def still_findings(frames: list, step: float) -> tuple[list[str], dict]:
    """Time in which nothing happens; `frames` are small, without the caption."""
    still = [moved(a, b) < MOVED_SHARE for a, b in zip(frames, frames[1:], strict=False)]
    longest = begin = count = 0
    for i, flag in enumerate(still):
        count = count + 1 if flag else 0
        if count > longest:
            longest, begin = count, i - count + 1
    share = sum(still) / len(still) if still else 1.0
    out = []
    if longest * step > MAX_STILL:
        out.append(f"STANDS_STILL: {longest * step:.1f} s from {begin * step:.1f} s")
    if share > MAX_STILL_SHARE:
        out.append(f"STANDS_STILL: {share:.0%} of the film, at most {MAX_STILL_SHARE:.0%}")
    return out, {"still_share": round(share, 3), "longest_still": round(longest * step, 2)}


def ink(frame) -> float:
    """Share of the picture that holds drawn things.

    A blank card has an area and four straight borders. A drawn thing has edges
    in many directions. So only cells with slanted edges count.
    """
    from PIL import Image, ImageChops, ImageFilter

    grey = frame.convert("L").resize((480, 270), Image.Resampling.LANCZOS)
    slopes = []
    for kernel in ((-1, 0, 1, -2, 0, 2, -1, 0, 1), (-1, -2, -1, 0, 0, 0, 1, 2, 1)):
        plus = grey.filter(ImageFilter.Kernel((3, 3), kernel, scale=2))
        minus = grey.filter(ImageFilter.Kernel((3, 3), [-k for k in kernel], scale=2))
        # the filter copies the outermost pixels, so they are cut off
        slopes.append(ImageChops.lighter(plus, minus).crop((1, 1, 479, 269)))
    slanted = ImageChops.darker(*slopes).point(lambda v: 255 if v > 7 else 0)
    cells = slanted.resize(CELLS, Image.Resampling.BOX).point(
        lambda v: 255 if v > 255 * 0.03 else 0
    )
    return cells.histogram()[255] / (CELLS[0] * CELLS[1])


def ink_findings(shots: list[tuple[str, object]]) -> tuple[list[str], dict]:
    shares = {name: ink(frame) for name, frame in shots}
    out = [
        f"NOTHING_DRAWN: shot {name!r}: {share:.0%} of the picture holds drawn things"
        for name, share in shares.items()
        if share < MIN_INK
    ]
    return out, {"least_ink": round(min(shares.values(), default=0.0), 3)}


def change(a, b) -> float:
    """Mean difference of two layouts, 0-255, without fine detail."""
    from PIL import Image, ImageChops, ImageStat

    small = [f.convert("RGB").resize(CELLS, Image.Resampling.BOX) for f in (a, b)]
    return sum(ImageStat.Stat(ImageChops.difference(*small)).mean) / 3


def sameness_findings(shots: list[tuple[str, object]]) -> list[str]:
    """Neighbours that are one picture with other words; words are hidden."""
    return [
        f"SAME_PICTURE: shots {a!r} and {b!r} differ only in words"
        for (a, one), (b, two) in zip(shots, shots[1:], strict=False)
        if change(one, two) < MIN_CHANGE
    ]


def text_contrast(with_text, without, box) -> float | None:
    """The contrast a viewer really gets: painted letters against what is behind."""
    area = tuple(max(0, round(v)) for v in box)
    if area[2] - area[0] < 4 or area[3] - area[1] < 4:
        return None
    a = list(with_text.crop(area).convert("RGB").get_flattened_data())
    b = list(without.crop(area).convert("RGB").get_flattened_data())
    pairs = sorted(
        ((sum(abs(x - y) for x, y in zip(p, q, strict=True)), p, q)
         for p, q in zip(a, b, strict=True)),
        reverse=True,
    )
    letters = [pair for pair in pairs if pair[0] > 12]
    if len(letters) < 30:
        return None
    _, ink_rgb, back = letters[len(letters) // 5]  # a full stroke, not its soft edge
    return page_audit.contrast_ratio(ink_rgb, back)


# -- running the film ----------------------------------------------------------
def _probe_part(project: str, times: list[float]) -> list[dict]:
    from playwright.sync_api import sync_playwright

    server, base = render_video.serve_project(Path(project))
    try:
        with sync_playwright() as playwright:
            browser, page = world_film._open(playwright, base.rstrip("/"))
            out = [page.evaluate(PROBE, t) for t in times]
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
    return out


def _look_part(project: str, wants: list[tuple[float, bool, bool]], scale: float) -> list[bytes]:
    from playwright.sync_api import sync_playwright

    server, base = render_video.serve_project(Path(project))
    try:
        with sync_playwright() as playwright:
            browser, page = world_film._open(playwright, base.rstrip("/"), scale)
            out = []
            for want in wants:
                page.evaluate(LOOK, list(want))
                out.append(page.screenshot(type="png"))
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
    return out


def _spread(pool, work, project: Path, items: list, jobs: int, *more) -> list:
    size = max(1, -(-len(items) // jobs))
    waits = [pool.submit(work, str(project), items[i : i + size], *more)
             for i in range(0, len(items), size)]
    return [result for wait in waits for result in wait.result()]


def pictures(pool, project: Path, wants: list, jobs: int, scale: float) -> list:
    from PIL import Image

    frames = _spread(pool, _look_part, project, wants, jobs, scale)
    return [Image.open(io.BytesIO(frame)).convert("RGB") for frame in frames]


def shot_times(manifest: dict) -> list[tuple[str, float]]:
    """The settled moment of each shot: three fifths into its run of sentences."""
    shots: list[list] = []
    for s in manifest["beats"]["sentences"]:
        start = float(s["start"]) + manifest["lead"]
        end = float(s["end"]) + manifest["lead"]
        if shots and shots[-1][0] == s.get("shot"):
            shots[-1][2] = end
        else:
            shots.append([s.get("shot") or s.get("id"), start, end])
    return [(name, a + (b - a) * 0.6) for name, a, b in shots]


def film_digest(project: Path) -> str:
    """One number for everything the picture is painted from."""
    digest = hashlib.sha256()
    files = [project / "manifest.json", project / "scene.html"]
    files += sorted((project / "world").rglob("*.js")) + sorted(project.glob("*.png"))
    for file in files:
        digest.update(file.name.encode() + b"\0" + file.read_bytes())
    return digest.hexdigest()


def gate(project: Path, jobs: int) -> dict:
    manifest = world_film.assemble(project)
    end = world_film.film_end(manifest["beats"], manifest["lead"])
    times = [i * STEP for i in range(int(end / STEP) + 1)]
    shots = shot_times(manifest)
    # Every sentence once, at its last word, when its picture is complete.
    spoken = [float(s["end"]) + manifest["lead"] for s in manifest["beats"]["sentences"]]
    with ProcessPoolExecutor(jobs) as pool:
        samples = _spread(pool, _probe_part, project, times, jobs)
        small = pictures(pool, project, [(t, False, True) for t in times], jobs, 0.125)
        bare = pictures(pool, project, [(t, False, False) for _, t in shots], jobs, 0.25)
        pairs = pictures(
            pool, project, [(t, True, w) for t in spoken for w in (True, False)], jobs, 1.0
        )
        read = _spread(pool, _probe_part, project, spoken, jobs)
    named = [(name, frame) for (name, _), frame in zip(shots, bare, strict=True)]
    found = size_findings(samples) + word_findings(samples) + caption_findings(samples)
    found += drawing_findings(samples) + narrate.pace_findings(manifest["beats"])
    start_command = (manifest.get("case") or {}).get("start")
    found += machine_findings(
        (x["text"] for s in samples for x in s["texts"]), [start_command] if start_command else []
    )
    still, numbers = still_findings(small, STEP)
    drawn, more = ink_findings(named)
    found += still + drawn + sameness_findings(named)
    worst = 21.0
    for i, sample in enumerate(read):
        for text in sample["texts"]:
            ratio = text_contrast(pairs[2 * i], pairs[2 * i + 1], text["box"])
            if ratio is None:
                continue
            worst = min(worst, ratio)
            if ratio < MIN_CONTRAST:
                found.append(
                    f"WEAK_CONTRAST: {text['text']!r} at {sample['t']:.1f} s: {ratio:.1f}:1"
                )
    return {"digest": film_digest(project), "passed": not found, "findings": found,
            "seconds": round(end, 1), **numbers, **more, "least_contrast": round(worst, 2)}


def require_pass(project: Path) -> None:
    """The master is rendered only from the film that passed."""
    try:
        record = json.loads((project / "gates.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise world_film.FilmError("GATES_MISSING: no gates.json: run film_gates.py first") from exc
    if not record.get("passed"):
        raise world_film.FilmError("GATES_FAILED: the gates did not pass; see gates.json")
    if record.get("digest") != film_digest(project):
        raise world_film.FilmError("GATES_OUTDATED: the film changed after the gates; run them again")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project", required=True, help="folder with film.json")
    parser.add_argument("--jobs", type=int, default=4, help=f"1-{world_film.MAX_JOBS}")
    args = parser.parse_args(argv)
    project = Path(args.project).resolve()
    try:
        record = gate(project, max(1, min(world_film.MAX_JOBS, args.jobs)))
    except (world_film.FilmError, render_video.RenderError) as exc:
        print(f"film_gates: {exc}", file=sys.stderr)
        return 1
    (project / "gates.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    for line in record["findings"]:
        print(line)
    print("film_gates: " + ", ".join(
        f"{k} {v}" for k, v in record.items() if k not in ("digest", "findings")))
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
