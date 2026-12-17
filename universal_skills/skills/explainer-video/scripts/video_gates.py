#!/usr/bin/env python3
"""Gates for a project video: text gates before the render, frame gates after.

Every gate measures what a viewer gets, never a proxy for it:

Text gates (run before any frame is rendered):
  RETIRED_NAME   a retired product name in narration or on-screen text
  JARGON         a term from the jargon lexicon in narration or on-screen text
  READING_LEVEL  a sentence over the word limit, or a grade over the limit
  UNGROUNDED     a number, tool name or URL the repository does not support

Frame gates (run on the frames the page actually painted):
  EMPTY_FRAME    too little of the content area carries ink, or one empty
                 hole is too large (measured on a grid of the real pixels)
  CLIPPED        a content box leaves the safe frame, overflows itself, or an
                 image is painted outside its container
  OVERLAP        two content boxes intersect, or one intersects the caption
  HALF_FADED     text painted at partial opacity at a time a viewer reads it
  STALE_FRAME    nothing changes on screen for longer than the limit
  REPEATED_VIEW  two scenes look alike (perceptual hash distance)

Each gate returns findings; a non-empty list refuses the build. A finding
names the check, the time and the evidence.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

RETIRED_NAMES = [
    "agent-connector-sdk", "agent_connector_sdk", "agent-utilities", "agent_utilities",
    "agent-webui", "agent-terminal-ui", "geniusbot", "graph-os", "graphos",
    "epistemic-graph", "epistemic_graph", "knuckles-agent",
]
# Terms a stranger cannot parse. The first mention of an allowed-with-gloss term
# is permitted only when the story's `glossed` list carries it.
JARGON = [
    "ontology", "ontologies", "owl", "shacl", "shex", "sparql", "cypher", "graphql", "uql",
    "virtual graph", "spec row", "spec rows", "crate", "wheel", "stdio", "streamable-http",
    "token budget", "evidence spine", "competency question", "federation", "orchestration",
    "multi-modal", "multimodal", "idempotent", "idempotency", "provenance", "bitemporal",
    "durable", "kernel", "harness", "semantic layer", "sdk", "mcp", "a2a", "rest api",
    "onboarding", "admission", "tenant", "namespace", "payload", "schema", "polyglot",
]
MAX_SENTENCE_WORDS = 20
MAX_GRADE = 9.0


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z][A-Za-z'\-]*", text)


def syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 1
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups) - (1 if w.endswith("e") and len(groups) > 1 else 0)
    return max(1, n)


def grade_level(sentences: list[str]) -> float:
    ws = [w for s in sentences for w in words(s)]
    if not ws or not sentences:
        return 0.0
    syl = sum(syllables(w) for w in ws)
    return 0.39 * (len(ws) / len(sentences)) + 11.8 * (syl / len(ws)) - 15.59


def number_tokens(text: str) -> list[str]:
    return re.findall(r"\b\d[\d,\.]*\b", text)


NUMBER_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
    "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
    "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "twenty-one": 21, "twenty-two": 22, "twenty-three": 23, "twenty-four": 24,
}


def text_gates(story: dict, facts: dict) -> list[dict]:
    """Findings over the narration and every on-screen string of the story.

    ``story`` is the expanded story: ``sentences`` (spoken) and ``screen`` (every
    string a viewer can read). ``facts`` holds the values the repository supports:
    ``numbers`` (set of ints the story may state), ``tools`` (set of tool names),
    ``urls`` (allowed link prefixes), ``allowed_words`` (extra plain words).
    """
    out: list[dict] = []
    spoken = [s["text"] for s in story["sentences"]]
    screen = list(story.get("screen", []))
    glossed = {g.lower() for g in story.get("glossed", [])}
    for where, texts in (("narration", spoken), ("screen", screen)):
        for t in texts:
            low = t.lower()
            for name in RETIRED_NAMES:
                if name in low:
                    out.append({"check": "RETIRED_NAME", "where": where, "text": t, "evidence": name})
            for j in JARGON:
                if j in glossed:
                    continue
                if re.search(r"(?<![a-z\-])" + re.escape(j) + r"(?![a-z\-])", low):
                    out.append({"check": "JARGON", "where": where, "text": t, "evidence": j})
    for t in spoken:
        n = len(words(t))
        if n > MAX_SENTENCE_WORDS:
            out.append({"check": "READING_LEVEL", "where": "narration", "text": t, "evidence": f"{n} words > {MAX_SENTENCE_WORDS}"})
    g = grade_level(spoken)
    if g > MAX_GRADE:
        out.append({"check": "READING_LEVEL", "where": "narration", "text": "(all)", "evidence": f"grade {g:.1f} > {MAX_GRADE}"})
    allowed = set(facts.get("numbers", []))
    for where, texts in (("narration", spoken), ("screen", screen + [])):
        for t in texts:
            for tok in number_tokens(t):
                try:
                    v = float(tok.replace(",", ""))
                except ValueError:
                    continue
                if v not in allowed and int(v) not in allowed and v not in facts.get("numbers_float", []) and abs(v) not in facts.get("numbers_float", []):
                    out.append({"check": "UNGROUNDED", "where": where, "text": t, "evidence": f"number {tok} not supported by the repository or the captured run"})
            for w in words(t):
                lw = w.lower()
                if lw in NUMBER_WORDS and NUMBER_WORDS[lw] >= 2 and NUMBER_WORDS[lw] not in allowed:
                    out.append({"check": "UNGROUNDED", "where": where, "text": t, "evidence": f"number word {lw} not supported"})
    tools = facts.get("tools", set())
    for t in spoken + screen:
        for m in re.findall(r"\b([a-z]+(?:_[a-z0-9]+){2,})\b", t):
            if tools and m not in tools:
                out.append({"check": "UNGROUNDED", "where": "text", "text": t, "evidence": f"tool {m} not served by the connector"})
    for t in screen:
        for m in re.findall(r"https?://[^\s\"']+", t):
            if not any(m.startswith(u) for u in facts.get("urls", [])):
                out.append({"check": "UNGROUNDED", "where": "screen", "text": t, "evidence": f"link {m} is not a repository or Pages link"})
    return out


# ---------------------------------------------------------------- frame gates

SAFE = 24            # px margin from the frame edge
GRID = 40            # px per occupancy cell
MIN_INK_SHARE = 0.42  # share of content-area cells that must carry something
MAX_HOLE_SHARE = 0.20  # largest empty rectangle, share of the content area
MAX_STILL_SECONDS = 3.2  # nothing changes on screen longer than this
MIN_SCENE_HASH_DISTANCE = 18


def _rect_intersection(a: dict, b: dict) -> float:
    w = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
    h = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
    return max(0.0, w) * max(0.0, h)


def _contains(a: dict, b: dict, slop: float = 2.0) -> bool:
    return (a["x"] - slop <= b["x"] and a["y"] - slop <= b["y"] and
            a["x"] + a["w"] + slop >= b["x"] + b["w"] and a["y"] + a["h"] + slop >= b["y"] + b["h"])


def probe_gates(t: float, probe: list[dict], frame_w=1920, frame_h=1080, settled: bool = True) -> list[dict]:
    """Layout findings from the DOM probe of one frame."""
    out: list[dict] = []
    boxes = [p for p in probe if p.get("box")]
    cap = next((p for p in probe if p.get("cap")), None)
    for p in boxes:
        if p["op"] < 0.02:
            continue
        if p["x"] < SAFE - 1 or p["y"] < SAFE - 1 or p["x"] + p["w"] > frame_w - SAFE + 1 or p["y"] + p["h"] > frame_h - SAFE + 1:
            out.append({"check": "CLIPPED", "t": t, "evidence": f"box leaves the safe frame: {p['text'][:40]!r} at {p['x']:.0f},{p['y']:.0f} {p['w']:.0f}x{p['h']:.0f}"})
        if p["sw"] > p["cw"] + 1 or p["sh"] > p["ch"] + 1:
            if p["cw"] > 0 and p["ch"] > 0 and not p.get("img"):
                out.append({"check": "CLIPPED", "t": t, "evidence": f"content overflows its box: {p['text'][:40]!r} scroll {p['sw']}x{p['sh']} client {p['cw']}x{p['ch']}"})
    # overlap between sibling boxes: nested boxes are fine, partial overlap is not
    # (two scenes cross-fading for a few frames is a transition, not a layout)
    for i, a in enumerate(boxes if settled else []):
        for b in boxes[i + 1:]:
            if a["op"] < 0.02 or b["op"] < 0.02:
                continue
            inter = _rect_intersection(a, b)
            if inter <= 4.0:
                continue
            if _contains(a, b) or _contains(b, a):
                continue
            out.append({"check": "OVERLAP", "t": t, "evidence": f"{a['text'][:30]!r} intersects {b['text'][:30]!r} by {inter:.0f}px2"})
    if settled and cap and cap["op"] > 0.5 and cap["text"].strip():
        for p in boxes:
            if p["op"] > 0.02 and _rect_intersection(p, cap) > 4.0:
                out.append({"check": "OVERLAP", "t": t, "evidence": f"content {p['text'][:30]!r} runs into the caption"})
    if settled:
        for p in probe:
            if p.get("text", "").strip() and 0.02 < p["op"] < 0.97:
                out.append({"check": "HALF_FADED", "t": t, "evidence": f"text at opacity {p['op']}: {p['text'][:40]!r}"})
    return out


def occupancy(img_rgb, bg_rgb, content_box) -> tuple[float, float]:
    """(ink share, largest empty rectangle share) of the content area.

    A cell carries ink when it holds strokes: pixels that differ strongly from
    the cell's own median colour (text, lines, glyphs, chart marks). A flat
    filled card with nothing in it is empty; so is the bare backdrop.
    """
    import numpy as np
    x0, y0, x1, y1 = content_box
    sub = img_rgb[y0:y1, x0:x1].astype("int16")
    h, w = sub.shape[:2]
    gx, gy = w // GRID, h // GRID
    occ = np.zeros((gy, gx), dtype=bool)
    for j in range(gy):
        for i in range(gx):
            cell = sub[j * GRID:(j + 1) * GRID, i * GRID:(i + 1) * GRID].reshape(-1, 3)
            med = np.median(cell, axis=0)
            dev = np.abs(cell - med).sum(axis=1)
            occ[j, i] = (dev > 90).mean() > 0.03
    # a block of text is content, not the gaps between its lines: a cell with
    # strokes in it or next to it is occupied (a one-cell, 40 px, dilation)
    pad = np.pad(occ, 1)
    occ = np.zeros_like(occ)
    for dj in (0, 1, 2):
        for di in (0, 1, 2):
            occ |= pad[dj:dj + gy, di:di + gx]
    ink = float(occ.mean())
    heights = [0] * gx
    best = 0
    for j in range(gy):
        for i in range(gx):
            heights[i] = 0 if occ[j, i] else heights[i] + 1
        stack: list[int] = []
        for i in range(gx + 1):
            cur = heights[i] if i < gx else 0
            while stack and heights[stack[-1]] >= cur:
                hh = heights[stack.pop()]
                ww = i if not stack else i - stack[-1] - 1
                best = max(best, hh * ww)
            stack.append(i)
    return ink, best / float(gx * gy)


def main() -> int:
    """List the gates; the driver `repo_video.py` runs them."""
    for name in ("RETIRED_NAME", "JARGON", "READING_LEVEL", "UNGROUNDED", "EMPTY_FRAME", "CLIPPED", "OVERLAP", "HALF_FADED", "STALE_FRAME", "REPEATED_VIEW"):
        print(name)
    return 0


def phash(img, size=16) -> int:
    from PIL import Image
    g = img.convert("L").resize((size, size), Image.LANCZOS)
    px = list(g.getdata())
    m = sum(px) / len(px)
    return sum(1 << i for i, v in enumerate(px) if v > m)


def hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


if __name__ == "__main__":
    import sys

    sys.exit(main())
