#!/usr/bin/env python3
"""Deterministic frame-seek rendering for the explainer-video skill.

Serves the project folder on a loopback port behind a root-containment
guard, opens the scene page in a headless Chromium, checks the
``window.renderAtTime(t)`` contract, seeks every frame in time order and
pipes the PNG frames into an FFmpeg argument list. An ``--audit`` mode
captures stills at given times and tiles them into a contact sheet.

The scene must be a pure function of time: no clock reads, no unseeded
randomness, no timers. The same times always give the same frames.

Usage:
  python scripts/render_video.py --html project/scene.html --duration 34 \
      --audio project/assets/mix.wav --out project/final.mp4
  python scripts/render_video.py --html project/scene.html \
      --audit 4.2,10.3,17.1 --out project/audit.jpg
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import math
import mimetypes
import re
import shutil
import struct
import subprocess
import sys
import threading
import urllib.parse
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MAX_DURATION = 3600.0
FPS_RANGE = (1, 120)
SIZE_RANGE = (16, 8192)
CRF_RANGE = (0, 51)
# R013 under R043: one visual per act persists across the act's beats while
# the narration re-frames the focus between sentences, so the cap counts runs
# of the same visual, not runs of the same kind, and sits above a whole act.
DEFAULT_VISUAL_CAP = 60.0
DEFAULT_MIN_HASH_DISTANCE = 10
# R038: nothing painted on screen for less than this can be read, so the
# audit refuses any beat shorter than it and any frame with no painted
# scene content.
MIN_BEAT_SECONDS = 2.5
# R013: every picture rests long enough to digest — a visual's contiguous
# span may not fall under this floor, so no overview or sheet flashes by.
DEFAULT_MIN_VISUAL_SECONDS = 3.0
# R054: no information page is a sea of bare background — a diagram frame
# may not be more than this fraction bare background. The probe downscales
# each still and reads a pixel as background when it sits within tolerance
# of its row's background colour, sampled in the left margin no content
# box reaches. The tolerance clears the page's own card fill — the sheet
# surface is the bare page, not content — while white panels, chart fills
# and type read as painted.
DEFAULT_EMPTY_SPACE_CAP = 0.40
EMPTY_SPACE_TOL = 16
EMPTY_SPACE_COLS = 240
EMPTY_SPACE_ROWS = 135
# R040: the WCAG AA floors — normal text needs 4.5:1, large text (24px
# or 18.66px bold and up) needs 3:1 to read against its backdrop.
CONTRAST_NORMAL_MIN = 4.5
CONTRAST_LARGE_MIN = 3.0
CONTRAST_LARGE_PX = 24.0
CONTRAST_BOLD_PX = 18.66
MAX_JOBS = 16

# The leak rules of the audit gate. Public media carries no internal host,
# name or local path: a scene text hits one of these rules when it names a
# filesystem root of the build host, a home directory, a private address or
# private domain, or a tool name that only exists on the build host. The
# neutral sandbox path a build runs terminal commands in is not a host root,
# so a command run there stays public; the rules below name the roots that
# never leave the host.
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

# On-screen text quality rules (US-EXPLAINER-VIDEO-R034): a frame carries
# reading text, never source markup and never a failure message.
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

# On-screen text density (US-EXPLAINER-VIDEO-R052): the screen carries
# keywords and short phrases, never prose. build_repo_video.py caps the
# derived text at the same per-block ceiling before the manifest assembles.
BLOCK_WORD_CAP = 24
SCENE_WORD_CAP = 160
TEXT_SENTENCE_END = re.compile(r"[.!?](?:\s|$)")


class RenderError(RuntimeError):
    """A refusal with a recovery hint for the person running the CLI."""


def resolve_within(root: Path, request_path: str) -> Path:
    """Resolve a request path inside ``root``, refusing any escape.

    Pure function: absolute paths, null bytes and any path that resolves
    outside the project root are refused. This is the guard that keeps the
    loopback file server from serving anything beyond the project folder.
    """
    if "\x00" in request_path:
        raise RenderError("a request path with a null byte was refused")
    if request_path.startswith(("/", "\\")) or (
        len(request_path) > 1 and request_path[1] == ":"
    ):
        raise RenderError(f"absolute request path {request_path!r} was refused")
    root_resolved = root.resolve()
    candidate = (root_resolved / request_path).resolve()
    if candidate != root_resolved and not candidate.is_relative_to(root_resolved):
        raise RenderError(f"request path {request_path!r} leaves the project root")
    return candidate


def frame_times(duration: float, fps: int) -> list[float]:
    """Exact frame timestamps for a render: ``i / fps`` in time order."""
    if (
        not isinstance(duration, (int, float))
        or isinstance(duration, bool)
        or duration <= 0
    ):
        raise RenderError(f"--duration must be a positive number, got {duration!r}")
    if duration > MAX_DURATION:
        raise RenderError(f"--duration {duration} exceeds {MAX_DURATION} seconds")
    if (
        not isinstance(fps, int)
        or isinstance(fps, bool)
        or not FPS_RANGE[0] <= fps <= FPS_RANGE[1]
    ):
        raise RenderError(f"--fps {fps} is out of range {FPS_RANGE}")
    count = int(round(duration * fps))
    if count < 1:
        raise RenderError(
            "the render would produce no frames; raise --fps or --duration"
        )
    return [i / fps for i in range(count)]


def build_ffmpeg_args(
    ffmpeg: str,
    out: Path,
    fps: int,
    width: int,
    height: int,
    crf: int,
    audio: Path | None,
) -> list[str]:
    """The FFmpeg argument list for piping PNG frames into an MP4."""
    if (
        not isinstance(width, int)
        or not SIZE_RANGE[0] <= width <= SIZE_RANGE[1]
        or width % 2
    ):
        raise RenderError(f"--width {width} must be an even number in {SIZE_RANGE}")
    if (
        not isinstance(height, int)
        or not SIZE_RANGE[0] <= height <= SIZE_RANGE[1]
        or height % 2
    ):
        raise RenderError(f"--height {height} must be an even number in {SIZE_RANGE}")
    if (
        not isinstance(crf, int)
        or isinstance(crf, bool)
        or not CRF_RANGE[0] <= crf <= CRF_RANGE[1]
    ):
        raise RenderError(f"--crf {crf} is out of range {CRF_RANGE}")
    args = [
        ffmpeg,
        "-y",
        "-v",
        "error",
        "-f",
        "image2pipe",
        "-vcodec",
        "png",
        "-framerate",
        str(fps),
        "-i",
        "pipe:0",
    ]
    if audio is not None:
        args += ["-i", str(audio)]
    args += [
        "-vf",
        f"scale={width}:{height}",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        str(crf),
        "-pix_fmt",
        "yuv420p",
    ]
    if audio is not None:
        args += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    args += ["-movflags", "+faststart", str(out)]
    return args


def build_audit_args(
    ffmpeg: str, pattern: str, out: Path, cols: int, rows: int
) -> list[str]:
    """The FFmpeg argument list for tiling stills into one contact sheet."""
    if cols < 1 or rows < 1 or cols * rows < 1:
        raise RenderError(f"audit tile grid {cols}x{rows} is invalid")
    return [
        ffmpeg,
        "-y",
        "-v",
        "error",
        "-framerate",
        "1",
        "-i",
        pattern,
        "-vf",
        f"scale=480:-2,tile={cols}x{rows}",
        "-frames:v",
        "1",
        str(out),
    ]


def require_ffmpeg() -> str:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise RenderError("ffmpeg is missing; install it and rerun")
    return ffmpeg


def make_handler(root: Path):
    """Build a request handler class that serves only files inside ``root``."""

    class GuardedHandler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *fmt_args: object) -> None:
            """Suppress the per-request access log."""
            _ = fmt, fmt_args  # Unused

        def do_GET(self) -> None:
            path_part = urllib.parse.urlparse(self.path).path
            rel = urllib.parse.unquote(path_part).lstrip("/")
            try:
                target = resolve_within(root, rel)
            except RenderError:
                self.send_error(403, "path refused")
                return
            if target.is_dir():
                target = target / "index.html"
            if not target.is_file():
                self.send_error(404, "not found")
                return
            mime = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
            data = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    return GuardedHandler


def serve_project(root: Path) -> tuple[ThreadingHTTPServer, str]:
    """Start the loopback server and return it with its base URL."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(root))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def check_scene_contract(page) -> None:
    """Refuse a scene page that does not expose the render contract."""
    kind = page.evaluate("() => typeof window.renderAtTime")
    if kind != "function":
        raise RenderError(
            "the scene page does not define window.renderAtTime(t); copy a "
            "template from references/templates/ and wire the manifest"
        )
    ready = page.evaluate("() => typeof window.__ASSETS_READY")
    if ready != "undefined":
        page.evaluate("() => window.__ASSETS_READY")


async def check_scene_contract_async(page) -> None:
    """The same contract check over an async page."""
    kind = await page.evaluate("() => typeof window.renderAtTime")
    if kind != "function":
        raise RenderError(
            "the scene page does not define window.renderAtTime(t); copy a "
            "template from references/templates/ and wire the manifest"
        )
    ready = await page.evaluate("() => typeof window.__ASSETS_READY")
    if ready != "undefined":
        await page.evaluate("() => window.__ASSETS_READY")


def beat_visual(beat: dict) -> str:
    """The visual identity of one beat: what the frame holds (R013).

    The same SVG for a diagram, the same catalogue question for a chain,
    the same command for a terminal; every other kind is its own visual.
    """
    scene = beat.get("scene") if isinstance(beat.get("scene"), dict) else {}
    kind = scene.get("kind")
    data = scene.get("data") if isinstance(scene.get("data"), dict) else {}
    if kind == "diagram":
        # R049: the visual the frame holds is the SVG the viewer sees. A
        # sentence that declares a deep-dive sheet holds the sheet, not
        # the overview beneath it, so the hold cap counts what is on
        # screen at each level.
        detail = data.get("detail")
        if detail:
            return f"svg:{detail}"
        labels = data.get("labels") or []
        return f"svg:{labels[0]}" if labels else f"kind:{kind}"
    if kind == "chain":
        return f"catalogue:{data.get('question', '')}"
    if kind == "terminal":
        return f"command:{data.get('command', '')}"
    return f"kind:{kind}"


def visual_at(manifest: dict, t: float) -> str:
    """The visual identity of the beat painted at time ``t``."""
    beats = manifest.get("beats") or []
    for beat in beats:
        if float(beat["start"]) <= t < float(beat["end"]):
            return beat_visual(beat)
    return beat_visual(beats[-1]) if beats else ""


def scene_spans(manifest: dict) -> list[dict]:
    """Contiguous runs of one visual identity across the beat table.

    Under R043 one visual persists across an act's beats, so the variety
    cap counts runs of the same visual, not runs of the same kind: a
    diagram act holds one SVG for its whole span, while a run of the same
    kind with different visuals is not one hold.
    """
    beats = manifest.get("beats") or []
    spans: list[dict] = []
    for beat in beats:
        scene = beat.get("scene")
        kind = scene.get("kind") if isinstance(scene, dict) else None
        visual = beat_visual(beat)
        start = float(beat["start"])
        end = float(beat["end"])
        if spans and spans[-1]["visual"] == visual:
            spans[-1]["end"] = end
        else:
            spans.append(
                {"kind": kind, "visual": visual, "start": start, "end": end}
            )
    return spans


def _png_gray_grid(png: bytes, cols: int = 9, rows: int = 8) -> list[list[int]]:
    """Decode a PNG to a small grayscale grid, stdlib only, for the dHash.

    Screenshots are 8-bit RGB or RGBA; each grid cell is the block mean of
    its pixel box, so thin glyph strokes carry their mass into the hash
    instead of falling between single-pixel sample points and vanishing.
    """
    if png[:8] != b"\x89PNG\r\n\x1a\n":
        raise RenderError("the audit still is not a PNG")
    position = 8
    width = height = 0
    color_type = 0
    idat = bytearray()
    while position + 8 <= len(png):
        length = struct.unpack(">I", png[position : position + 4])[0]
        chunk = png[position + 4 : position + 8]
        data = png[position + 8 : position + 8 + length]
        if chunk == b"IHDR":
            width, height, _depth, color_type = struct.unpack(">IIBB", data[:10])
        elif chunk == b"IDAT":
            idat += data
        elif chunk == b"IEND":
            break
        position += 12 + length
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(color_type)
    if channels is None or width == 0 or height == 0:
        raise RenderError("the audit still carries an unsupported PNG colour type")
    raw = zlib.decompress(bytes(idat))
    stride = width * channels
    previous = bytearray(stride)
    rows_out: list[list[int]] = []
    cursor = 0
    for _y in range(height):
        filter_kind = raw[cursor]
        cursor += 1
        line = bytearray(raw[cursor : cursor + stride])
        cursor += stride
        if filter_kind == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 255
        elif filter_kind == 2:
            for i in range(stride):
                line[i] = (line[i] + previous[i]) & 255
        elif filter_kind == 3:
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((left + previous[i]) // 2)) & 255
        elif filter_kind == 4:
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                up = previous[i]
                corner = previous[i - channels] if i >= channels else 0
                estimate = left + up - corner
                pa, pb, pc = (
                    abs(estimate - left),
                    abs(estimate - up),
                    abs(estimate - corner),
                )
                if pa <= pb and pa <= pc:
                    predicted = left
                elif pb <= pc:
                    predicted = up
                else:
                    predicted = corner
                line[i] = (line[i] + predicted) & 255
        elif filter_kind != 0:
            raise RenderError("the audit still carries an unknown PNG filter")
        rows_out.append(list(line))
        previous = line
    grid: list[list[int]] = []
    col_edges = [gx * width // cols for gx in range(cols)] + [width]
    row_edges = [gy * height // rows for gy in range(rows)] + [height]
    gray_rows: list[list[int]] = []
    for row in rows_out:
        if channels >= 3:
            gray_rows.append(
                [
                    (row[i] * 299 + row[i + 1] * 587 + row[i + 2] * 114) // 1000
                    for i in range(0, width * channels, channels)
                ]
            )
        else:
            gray_rows.append(list(row))
    for gy in range(rows):
        y0, y1 = row_edges[gy], row_edges[gy + 1]
        band = gray_rows[y0:y1]
        grid.append(
            [
                sum(sum(b[c0:c1]) for b in band) // ((y1 - y0) * (c1 - c0))
                for c0, c1 in zip(col_edges, col_edges[1:])
            ]
        )
    return grid


def dhash(png: bytes) -> int:
    """A 256-bit difference hash of one still: gradient direction per cell.

    The grid is 17x16 so a text band on a flat background still flips enough
    cells for two different scenes to separate; a 9x8 grid read every
    text-centric scene as near-identical.
    """
    grid = _png_gray_grid(png, 17, 16)
    bits = 0
    for y in range(16):
        for x in range(16):
            bits = (bits << 1) | (1 if grid[y][x] < grid[y][x + 1] else 0)
    return bits


def hamming(left: int, right: int) -> int:
    """The number of differing bits between two hashes."""
    return bin(left ^ right).count("1")


def variety_findings(
    spans: list[dict],
    times: list[float],
    stills: list[bytes],
    cap: float,
    min_distance: int,
    visuals: list[str] | None = None,
    floor: float = DEFAULT_MIN_VISUAL_SECONDS,
) -> list[str]:
    """The audit refusals: visual holds out of bounds, near-identical stills.

    Every finding names the offending time span so the person can fix the
    beat-to-scene mapping instead of guessing. Under R043 one visual is
    the intended hold across an act: consecutive stills of beats sharing
    one visual identity are exempt from the distance gate, which measures
    change across visual boundaries. The hold is bounded both ways (R013):
    over the cap a visual stalls the film, under the floor it flashes by
    before the viewer can digest it.
    """
    findings: list[str] = []
    for span in spans:
        if span["kind"] is None:
            continue
        held = span["end"] - span["start"]
        if held > cap:
            findings.append(
                f"the visual {span['visual']!r} holds the frame for {held:.1f}s "
                f"(from {span['start']:.2f}s to {span['end']:.2f}s), over the "
                f"{cap:.1f}s cap; split the act across more visuals"
            )
        elif held < floor:
            findings.append(
                f"the visual {span['visual']!r} holds the frame for {held:.2f}s "
                f"(from {span['start']:.2f}s to {span['end']:.2f}s), under the "
                f"{floor:.1f}s floor; every picture rests long enough to digest "
                "before the camera moves — lengthen the act or merge its beats"
            )
    hashes = [dhash(still) for still in stills]
    for index in range(len(hashes) - 1):
        if visuals and visuals[index] == visuals[index + 1]:
            # R043: one persisted visual across consecutive beats is the
            # intended hold, not a stalled frame.
            continue
        distance = hamming(hashes[index], hashes[index + 1])
        if distance < min_distance:
            findings.append(
                f"the audit frames at {times[index]:.2f}s and "
                f"{times[index + 1]:.2f}s are near-identical "
                f"(hash distance {distance} below {min_distance})"
            )
    return findings


def beat_findings(manifest: dict) -> list[str]:
    """The duration refusals (R038): no beat is shorter than a readable look.

    A beat the master paints for under ``MIN_BEAT_SECONDS`` flashes past the
    viewer — the intro header that reads as a tenth of a millisecond — so the
    audit names every short beat instead of rendering it.
    """
    findings: list[str] = []
    beats = manifest.get("beats") or []
    for index, beat in enumerate(beats):
        if not isinstance(beat, dict):
            continue
        start = float(beat["start"])
        end = float(beat["end"])
        held = end - start
        if held < MIN_BEAT_SECONDS:
            text = str(beat.get("text") or "")
            excerpt = (text[:48] + "...") if len(text) > 48 else text
            findings.append(
                f"beat {index} ({excerpt!r}) holds the frame for {held:.2f}s "
                f"(from {start:.2f}s to {end:.2f}s), under the "
                f"{MIN_BEAT_SECONDS:.1f}s floor; nothing painted that "
                "briefly can be read, merge it with its neighbour"
            )
    return findings


def blend_findings(frames: list[dict]) -> list[str]:
    """The crossfade refusals (R053): a sampled frame blends two levels.

    The film never crossfades: the two-level drill is a camera zoom and
    the sheet's opacity is only ever 0 or 1, so a sampled frame caught
    between the two levels names the blend instead of rendering it.
    """
    findings: list[str] = []
    for index, frame in enumerate(frames):
        opacity = frame.get("detail_opacity")
        if opacity is None:
            continue
        if 0.05 < opacity < 0.95:
            findings.append(
                f"rendered frame {index} catches the detail layer mid-blend "
                f"(opacity {opacity:.2f}); the film never crossfades — a "
                "visual change is a camera zoom or a cut between settled "
                "levels, and the sheet's opacity stays 0 or 1"
            )
    return findings


def _png_to_rgb_raw(png: bytes, ffmpeg: str) -> bytes:
    """Downscale one audit still through ffmpeg and return its raw RGB rows."""
    command = [
        ffmpeg,
        "-loglevel", "error",
        "-i", "pipe:0",
        "-vf", f"scale={EMPTY_SPACE_COLS}:{EMPTY_SPACE_ROWS}",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ]
    result = subprocess.run(command, input=png, capture_output=True)
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", errors="replace")[:200]
        raise RenderError(f"the density probe failed to read a still: {detail}")
    raw = result.stdout
    if len(raw) != EMPTY_SPACE_COLS * EMPTY_SPACE_ROWS * 3:
        raise RenderError("the density probe returned the wrong row count")
    return raw


def _empty_fraction(
    raw: bytes,
    cols: int = EMPTY_SPACE_COLS,
    rows: int = EMPTY_SPACE_ROWS,
    tol: int = EMPTY_SPACE_TOL,
) -> float:
    """The fraction of a downscaled frame that is bare background.

    A pixel counts as bare background when it sits within tolerance of its
    row's background colour — sampled in the frame's left margin, the band
    no content box reaches — so the probe follows the page's own gradient
    instead of assuming one flat colour.
    """
    empty = 0
    for y in range(rows):
        row = raw[y * cols * 3:(y + 1) * cols * 3]
        bg = row[9:12]
        for x in range(cols):
            px = row[x * 3:x * 3 + 3]
            if (
                abs(px[0] - bg[0]) <= tol
                and abs(px[1] - bg[1]) <= tol
                and abs(px[2] - bg[2]) <= tol
            ):
                empty += 1
    return empty / (cols * rows)


def empty_space_findings(
    stills: list[bytes],
    visuals: list[str],
    times: list[float],
    cap: float,
    ffmpeg: str,
    tol: int = EMPTY_SPACE_TOL,
) -> list[str]:
    """The sparse-page refusals (R054): a diagram page too bare.

    Every settled diagram still — an overview or a sheet the frame holds —
    is measured against the background it paints on; a frame more than the
    cap bare names the frame and the visual so the page can be filled with
    the information it carries. Title, end-card and the non-diagram kinds
    are chrome, not information pages, and are never measured.
    """
    findings: list[str] = []
    for index, still in enumerate(stills):
        visual = visuals[index] if index < len(visuals) else ""
        if not visual.startswith("svg:"):
            continue
        raw = _png_to_rgb_raw(still, ffmpeg)
        fraction = _empty_fraction(raw, tol=tol)
        if fraction > cap:
            findings.append(
                f"the frame at {times[index]:.2f}s ({visual}) paints "
                f"{fraction:.0%} bare background, over the {cap:.0%} cap; "
                "fill the page with the information it carries — bigger "
                "boxes, more of them, denser type — while the words stay "
                "capped (R052)"
            )
    return findings


def blank_findings(frames: list[dict]) -> list[str]:
    """The blank-frame refusals (R038): a sampled frame paints no content.

    A frame whose scene elements are all unpainted is a flash the viewer
    never reads; every sampled frame must carry at least one painted node.
    """
    findings: list[str] = []
    for index, frame in enumerate(frames):
        content = frame.get("content") or []
        painted = any(node.get("painted") for node in content)
        if not painted:
            findings.append(
                f"rendered frame {index} paints no scene content; every "
                "element is unpainted, so the frame is a blank flash the "
                "viewer never reads"
            )
    return findings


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


def text_density_findings(frames: list[dict]) -> list[str]:
    """The density refusals (R052): the screen carries keywords, never a wall.

    Each finding names the frame and the block whose words run past the
    per-block ceiling, the block that reads as a paragraph, or the frame
    whose scene text runs past the scene ceiling, so full sentences live in
    the narration and captions while the screen shows the skeleton.
    """
    findings: list[str] = []
    for frame_index, frame in enumerate(frames):
        blocks = frame.get("density") or []
        total = 0
        for block in blocks:
            words = int(block.get("words") or 0)
            total += words
            text = str(block.get("text") or "")
            if words > BLOCK_WORD_CAP:
                findings.append(
                    f"rendered frame {frame_index}: TEXT_WALL — "
                    f"{block.get('desc')} paints {text!r} carrying {words} "
                    f"words past the {BLOCK_WORD_CAP}-word ceiling; keep the "
                    "block to keywords and phrases"
                )
            elif words >= 10 and len(TEXT_SENTENCE_END.findall(text)) > 1:
                findings.append(
                    f"rendered frame {frame_index}: TEXT_WALL — "
                    f"{block.get('desc')} paints {text!r} reading as a "
                    "paragraph; full sentences live in the narration, the "
                    "screen shows the skeleton"
                )
        if total > SCENE_WORD_CAP:
            findings.append(
                f"rendered frame {frame_index}: TEXT_WALL — the scene paints "
                f"{total} words past the {SCENE_WORD_CAP}-word scene ceiling; "
                "cut the busiest block or move it to the narration"
            )
    return findings


def leak_findings(manifest: dict, dom_texts: list[str]) -> list[str]:
    """The leak refusals: host roots, home dirs, private names in scene text.

    Every scene's text is scanned twice: the manifest the page paints from,
    and the text the rendered frame carries. A hit names the scene and the
    offending string, so the build fixes the scene source instead of
    guessing which of a hundred strings leaked.
    """
    findings: list[str] = []
    seen: set[str] = set()

    def scan(where: str, text: str) -> None:
        for rule, pattern in LEAK_RULES:
            for match in pattern.finditer(text):
                finding = f"{where}: {rule} hit {match.group(0)!r}"
                if finding not in seen:
                    seen.add(finding)
                    findings.append(finding)
        for name in INTERNAL_TOOL_NAMES:
            if name in text:
                finding = f"{where}: internal-tool hit {name!r}"
                if finding not in seen:
                    seen.add(finding)
                    findings.append(finding)

    beats = manifest.get("beats") or []
    for index, beat in enumerate(beats):
        scene = beat.get("scene") if isinstance(beat.get("scene"), dict) else {}
        scan(
            f"scene {index} ({scene.get('kind')})",
            json.dumps(scene.get("data") or {}),
        )
    scan("manifest title", str(manifest.get("title") or ""))
    scan("manifest tagline", str(manifest.get("tagline") or ""))
    for index, text in enumerate(dom_texts):
        scan(f"rendered frame {index}", text)
    return findings


def text_findings(manifest: dict, dom_texts: list[str]) -> list[str]:
    """The on-screen text refusals: markdown marks and error strings.

    A frame paints reading text: the brand and reading surfaces carry no
    markdown artifacts and no failure message, while a code scene keeps its
    source (code is code) but still refuses an error it carries. The rendered
    frames refuse a traceback or an error line wherever it appears, so a
    failed terminal command can never reach the master.
    """
    findings: list[str] = []
    seen: set[str] = set()

    def scan(where: str, text: str, markdown: bool) -> None:
        rules = list(MARKDOWN_RULES) if markdown else []
        rules = rules + ERROR_TEXT_RULES
        for rule, pattern in rules:
            for match in pattern.finditer(text):
                finding = f"{where}: {rule} hit {match.group(0)!r}"
                if finding not in seen:
                    seen.add(finding)
                    findings.append(finding)

    scan("manifest title", str(manifest.get("title") or ""), True)
    scan("manifest tagline", str(manifest.get("tagline") or ""), True)
    for index, beat in enumerate(manifest.get("beats") or []):
        scene = beat.get("scene") if isinstance(beat.get("scene"), dict) else {}
        kind = str(scene.get("kind") or "")
        scan(
            f"scene {index} ({kind})",
            json.dumps(scene.get("data") or {}),
            kind != "code",
        )
    for index, text in enumerate(dom_texts):
        scan(f"rendered frame {index}", text, False)
    return findings


def chain_frame_findings(frames: list[dict]) -> list[str]:
    """The off-frame refusals: every painted hop sits inside the stage.

    The hop row fits itself to the scene box in the template; this check is
    the refusal when a hop still crosses the frame edge, naming the frame and
    the painted span so the fix is the row fit, never a guess.
    """
    findings: list[str] = []
    for index, frame in enumerate(frames):
        chain = frame.get("chain") or {}
        stage = chain.get("stage") or {}
        if not stage:
            continue
        for node in chain.get("nodes") or []:
            inside = (
                node["left"] >= stage["left"] - 1
                and node["right"] <= stage["right"] + 1
                and node["top"] >= stage["top"] - 1
                and node["bottom"] <= stage["bottom"] + 1
            )
            if not inside:
                findings.append(
                    f"frame {index}: a chain hop is painted outside the frame "
                    f"({node['left']:.0f}-{node['right']:.0f}px against a stage "
                    f"{stage['left']:.0f}-{stage['right']:.0f}px); fit the hop "
                    "row to the scene box"
                )
                break
    return findings


def _boxes_overlap(left: dict, right: dict) -> bool:
    """True when two rectangles share more than a pixel on both axes."""
    x = min(left["right"], right["right"]) - max(left["left"], right["left"])
    y = min(left["bottom"], right["bottom"]) - max(left["top"], right["top"])
    return x > 1 and y > 1


def layout_findings(frames: list[dict]) -> list[str]:
    """The caption-safe-area refusals: content must never sit under the pill.

    The caption pill is the reading surface of the frame; a scene that
    grows into it hides its own content. Every captured frame reports the
    caption rectangle and the rectangles of its content boxes, and any
    intersection refuses the sheet naming the frame and the box.
    """
    findings: list[str] = []
    for index, frame in enumerate(frames):
        caption = frame["caption"]
        for content in frame["content"]:
            if _boxes_overlap(content, caption):
                findings.append(
                    f"frame {index}: content box {content['desc']} spans "
                    f"{content['top']:.0f}-{content['bottom']:.0f}px and "
                    f"intersects the caption safe area (caption top "
                    f"{caption['top']:.0f}px); lay the scene above the caption"
                )
    return findings


def diagram_findings(frames: list[dict]) -> list[str]:
    """The cut-between-elements and source-corner refusals.

    A diagram zoom may cut only between elements: every top-level element
    of the SVG sits fully inside or fully outside the viewport, never
    straddling its edge, and the source label intersects no other content
    box. A frame that cuts through an element or paints its label over
    content refuses the sheet, naming the frame and the element.
    """
    findings: list[str] = []
    for index, frame in enumerate(frames):
        diagram = frame.get("diagram") or {}
        holder = diagram.get("holder") or {}
        if holder:
            for element in diagram.get("elements") or []:
                inside = (
                    element["left"] >= holder["left"] - 1
                    and element["right"] <= holder["right"] + 1
                    and element["top"] >= holder["top"] - 1
                    and element["bottom"] <= holder["bottom"] + 1
                )
                outside = (
                    element["right"] <= holder["left"]
                    or element["left"] >= holder["right"]
                    or element["bottom"] <= holder["top"]
                    or element["top"] >= holder["bottom"]
                )
                if not inside and not outside:
                    findings.append(
                        f"frame {index}: the diagram zoom cuts through "
                        f"{element['desc']} ({element['left']:.0f}-"
                        f"{element['right']:.0f}px against a viewport "
                        f"{holder['left']:.0f}-{holder['right']:.0f}px); "
                        "widen, shift or zoom out until the cut falls "
                        "between elements"
                    )
        for content in frame.get("content") or []:
            if not content.get("source"):
                continue
            for other in frame.get("content") or []:
                if other is content or other.get("source"):
                    continue
                if _boxes_overlap(content, other):
                    findings.append(
                        f"frame {index}: the diagram source label intersects "
                        f"{other['desc']}; keep the label in its reserved "
                        "corner"
                    )
    return findings


def chain_findings(manifest: dict) -> list[str]:
    """The chain rule re-checked on the manifest the page paints from.

    Every painted chain window holds at most six hops, every hop EXISTS
    with at most one INFERRABLE, and the repository itself among the hops,
    so a manifest that slipped a gap or a foreign chain past the build
    driver refuses the sheet instead of reaching the frame.
    """
    findings: list[str] = []
    repo = str(manifest.get("repo") or "")
    for index, beat in enumerate(manifest.get("beats") or []):
        scene = beat.get("scene") if isinstance(beat.get("scene"), dict) else {}
        if scene.get("kind") != "chain":
            continue
        where = f"scene {index} (chain)"
        hops = (scene.get("data") or {}).get("hops") or []
        joins = [str(hop.get("join") or "").upper() for hop in hops]
        if len(hops) > 6:
            findings.append(
                f"{where}: the chain paints {len(hops)} hops; the cap is 6"
            )
        gaps = [join for join in joins if join not in ("EXISTS", "INFERRABLE")]
        if gaps:
            findings.append(
                f"{where}: the chain paints a {gaps[0]} join; a chain scene "
                "shows only EXISTS hops with at most one INFERRABLE"
            )
        if joins.count("INFERRABLE") > 1:
            findings.append(
                f"{where}: the chain paints {joins.count('INFERRABLE')} "
                "INFERRABLE hops; at most one is allowed"
            )
        if repo and not any(
            str(hop.get("node") or "") == repo
            or str(hop.get("node") or "").startswith(repo + "-")
            for hop in hops
        ):
            findings.append(
                f"{where}: the chain paints without {repo} as a hop"
            )
    return findings


def audit_findings(
    manifest: dict,
    spans: list[dict],
    times: list[float],
    stills: list[bytes],
    dom_texts: list[str],
    frames: list[dict],
    cap: float,
    min_distance: int,
    visuals: list[str] | None = None,
    floor: float = DEFAULT_MIN_VISUAL_SECONDS,
    empty_space_cap: float | None = None,
    ffmpeg: str | None = None,
) -> list[str]:
    """Every audit refusal in one list: variety, duration, blanks, leaks,
    text, contrast, layout, diagram, chain, blends and bare background."""
    density: list[str] = []
    if empty_space_cap is not None and ffmpeg and visuals:
        density = empty_space_findings(
            stills, visuals, times, empty_space_cap, ffmpeg
        )
    return (
        variety_findings(spans, times, stills, cap, min_distance, visuals, floor)
        + beat_findings(manifest)
        + blank_findings(frames)
        + blend_findings(frames)
        + leak_findings(manifest, dom_texts)
        + text_findings(manifest, dom_texts)
        + contrast_findings(frames)
        + overflow_findings(frames)
        + text_density_findings(frames)
        + layout_findings(frames)
        + diagram_findings(frames)
        + chain_findings(manifest)
        + chain_frame_findings(frames)
        + density
    )


def capture_plan(times: list[float], jobs: int) -> list[list[tuple[int, float]]]:
    """Round-robin the frame indices over ``jobs`` pages of one browser."""
    if not isinstance(jobs, int) or isinstance(jobs, bool) or not 1 <= jobs <= MAX_JOBS:
        raise RenderError(f"--jobs {jobs} is out of range 1-{MAX_JOBS}")
    if not times:
        raise RenderError("the render would produce no frames")
    return [
        [(index, times[index]) for index in range(position, len(times), jobs)]
        for position in range(jobs)
    ]


def write_audit_record(path: Path, record: dict) -> None:
    """Write the audit record the full render checks before capturing."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def load_audit_record(path: Path, html_path: Path, manifest_path: Path) -> dict:
    """Refuse a missing or stale audit record by naming the mismatch."""
    if not path.is_file():
        raise RenderError(
            f"no audit record at {path}; run --audit on this scene first "
            "(the contact sheet is mandatory before the full render)"
        )
    record = json.loads(path.read_text(encoding="utf-8"))
    html_sha = hashlib.sha256(html_path.read_bytes()).hexdigest()
    manifest_sha = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    if record.get("html_sha256") != html_sha:
        raise RenderError(
            f"the audit record at {path} names a different scene page; rerun --audit"
        )
    if record.get("manifest_sha256") != manifest_sha:
        raise RenderError(
            f"the audit record at {path} names a different manifest; rerun --audit"
        )
    return record


async def _open_pages(
    playwright, base_url: str, html_name: str, jobs: int, width: int, height: int
):
    """One browser, ``jobs`` pages on one context, each loaded on the scene."""
    browser = await playwright.chromium.launch(
        headless=True,
        args=["--hide-scrollbars", "--force-color-profile=srgb"],
    )
    context = await browser.new_context(
        viewport={"width": width, "height": height},
        device_scale_factor=1,
    )
    pages = []
    for _ in range(jobs):
        page = await context.new_page()
        await page.goto(base_url + "/" + html_name, wait_until="load")
        await check_scene_contract_async(page)
        pages.append(page)
    return browser, pages


AUDIT_PROBE_JS = r"""(t) => {
  window.renderAtTime(t);
  const caption = document.getElementById("caption").getBoundingClientRect();
  // R048: visibility is the viewer's. A settled detail sheet carries an
  // opaque background over the whole diagram holder, so the overview
  // beneath is not visible to the viewer: every measurement skips what
  // the settled cover hides and measures the sheet the viewer sees.
  const detailEl = document.getElementById("diagram-detail");
  let detailCovers = false;
  if (detailEl) {
    const ds = getComputedStyle(detailEl);
    const parts = String(ds.backgroundColor || "").match(/[\d.]+/g);
    const opaque = Boolean(parts) && parts.length >= 3
      && (parts.length < 4 || parseFloat(parts[3]) >= 0.95);
    detailCovers = ds.visibility !== "hidden" && ds.display !== "none"
      && parseFloat(ds.opacity) > 0.95 && opaque;
  }
  const covered = (node) => detailCovers
    && node.closest("#diagram-svg") !== null
    && node.closest("#diagram-detail") === null;
  const clips = (node) => {
    // The rect a viewer sees: an overflow-hidden ancestor (the diagram
    // viewport, the stage) clips everything outside it, so a zoomed svg
    // whose geometry runs past its holder is measured as clipped, not as
    // content growing under the caption.
    let rect = node.getBoundingClientRect();
    let parent = node.parentElement;
    while (parent && parent !== document.documentElement) {
      const style = getComputedStyle(parent);
      if (style.overflow !== "visible" || style.overflowX !== "visible"
          || style.overflowY !== "visible") {
        const clip = parent.getBoundingClientRect();
        rect = {
          top: Math.max(rect.top, clip.top),
          bottom: Math.min(rect.bottom, clip.bottom),
          left: Math.max(rect.left, clip.left),
          right: Math.min(rect.right, clip.right),
          width: Math.min(rect.right, clip.right) - Math.max(rect.left, clip.left),
          height: Math.min(rect.bottom, clip.bottom) - Math.max(rect.top, clip.top),
        };
      }
      parent = parent.parentElement;
    }
    return rect;
  };
  const content = [];
  document.querySelectorAll("#scene *").forEach((node) => {
    const rect = clips(node);
    if (rect.width > 0 && rect.height > 0) {
      const text = String(node.innerText ?? node.textContent ?? "").trim();
      if (text) {
        const className = node.getAttribute("class") || "";
        const style = getComputedStyle(node);
        content.push({
          desc: node.tagName.toLowerCase() +
            (className ? "." + className.split(" ")[0] : ""),
          top: rect.top, bottom: rect.bottom, left: rect.left, right: rect.right,
          // The source label is the whole .diagram-source subtree: the
          // container and its chips are one label, so the corner refusal
          // measures the label against other content, never a chip
          // against the very container that holds it.
          source: Boolean(node.closest) &&
            Boolean(node.closest(".diagram-source")),
          // R038: a node counts as painted only when the viewer can see
          // it — visible, displayed and above the opacity floor.
          painted: style.visibility !== "hidden" && style.display !== "none" &&
            parseFloat(style.opacity) > 0.05,
        });
      }
    }
  });
  // The diagram viewport and its unclipped element boxes: the cut-between-
  // elements rule measures every top-level element against the holder it
  // is painted in, so a zoom that slices a card at the frame edge refuses.
  let diagram = null;
  const holderEl = document.getElementById("diagram-svg");
  const svgEl = holderEl && holderEl.querySelector("svg");
  if (svgEl) {
    const hr = holderEl.getBoundingClientRect();
    const elements = [];
    Array.from(svgEl.children).forEach((node) => {
      // R024: an element marked data-backdrop is the frame's scaffolding —
      // its background plane or its label-less connector group — and is
      // never a cut target, so the audit measures the same set the
      // template's cut-safe search measures.
      if (node.getAttribute && node.getAttribute("data-backdrop")) return;
      const r = node.getBoundingClientRect();
      if (r.width > 0 && r.height > 0) {
        const className = node.getAttribute("class") || "";
        elements.push({
          desc: node.tagName.toLowerCase() +
            (className ? "." + className.split(" ")[0] : ""),
          top: r.top, bottom: r.bottom, left: r.left, right: r.right,
        });
      }
    });
    diagram = {
      holder: {
        top: hr.top, bottom: hr.bottom, left: hr.left, right: hr.right,
      },
      elements: elements,
    };
  }
  // The chain hops as painted, raw rects against the stage: a hop sliced
  // off the frame edge refuses the sheet (the hop row fits itself in the
  // template; this is the refusal when it still does not).
  let chain = null;
  const chainNodes = Array.from(document.querySelectorAll(".chain-node"));
  if (chainNodes.length) {
    const sr = document.getElementById("stage").getBoundingClientRect();
    chain = {
      stage: {
        top: sr.top, bottom: sr.bottom, left: sr.left, right: sr.right,
      },
      nodes: chainNodes.map((node) => {
        const r = node.getBoundingClientRect();
        return {
          top: r.top, bottom: r.bottom, left: r.left, right: r.right,
        };
      }),
    };
  }
  // R040: every painted string against the backdrop behind it. The
  // backdrop of SVG text is the nearest earlier shape that actually
  // covers it — a gradient fill is unmeasurable and skipped — or,
  // failing that, the sheet background the SVG asset carries for
  // itself; the backdrop of HTML text is the nearest opaque ancestor.
  const SHAPE_TAGS = new Set([
    "rect", "circle", "ellipse", "path", "polygon", "polyline", "line",
    "use", "image", "text",
  ]);
  const colorOf = (value) => {
    const match = String(value || "").match(/rgba?\([^)]+\)/);
    return match ? match[0] : null;
  };
  const opaqueOf = (value) => {
    const color = colorOf(value);
    if (!color) return null;
    const parts = color.match(/[\d.]+/g).map(parseFloat);
    const alpha = parts.length > 3 ? parts[3] : 1;
    return alpha >= 0.95 ? color : null;
  };
  const covers = (shape, box) => {
    // A backdrop only counts when it actually sits behind the text: the
    // shape's box must overlap at least half of the text box. Stacked
    // header texts therefore fall through to the sheet, not to each other.
    const s = shape.getBoundingClientRect();
    const w = Math.min(s.right, box.right) - Math.max(s.left, box.left);
    const h = Math.min(s.bottom, box.bottom) - Math.max(s.top, box.top);
    if (w <= 0 || h <= 0) return false;
    const area = box.width * box.height;
    return area > 0 && (w * h) / area >= 0.5;
  };
  const backdropOf = (node) => {
    if (node.ownerSVGElement) {
      const box = node.getBoundingClientRect();
      let sibling = node.previousElementSibling;
      while (sibling) {
        if (SHAPE_TAGS.has(sibling.tagName.toLowerCase()) && covers(sibling, box)) {
          const fill = getComputedStyle(sibling).fill;
          if (fill && fill !== "none") {
            if (/url\(/.test(fill)) return null;
            return opaqueOf(fill);
          }
        }
        sibling = sibling.previousElementSibling;
      }
      return opaqueOf(getComputedStyle(node.ownerSVGElement).backgroundColor);
    }
    let el = node;
    while (el) {
      const style = getComputedStyle(el);
      if (style.backgroundImage && style.backgroundImage !== "none") {
        return null;
      }
      const opaque = opaqueOf(style.backgroundColor);
      if (opaque) return opaque;
      el = el.parentElement;
    }
    return null;
  };
  const contrast = [];
  ["#scene", "#caption"].forEach((selector) => {
    const root = document.querySelector(selector);
    if (!root) return;
    [root]
      .concat(Array.from(root.querySelectorAll("*")))
      .forEach((node) => {
        const text = String(node.innerText ?? node.textContent ?? "").trim();
        if (!text) return;
        // Only nodes that paint their own text: a container whose text
        // comes from descendants is measured through those descendants,
        // and non-visual SVG furniture (title, desc) paints nothing.
        const paintsOwnText = Array.from(node.childNodes).some(
          (child) => child.nodeType === 3 && child.textContent.trim()
        );
        if (!paintsOwnText) return;
        const NON_VISUAL_SVG = new Set(["title", "desc", "metadata"]);
        if (node.ownerSVGElement
            && NON_VISUAL_SVG.has(node.tagName.toLowerCase())) return;
        const ownRect = node.getBoundingClientRect();
        if (ownRect.width <= 0 || ownRect.height <= 0) return;
        const style = getComputedStyle(node);
        const bg = backdropOf(node);
        if (!bg) return;
        const fg = node.ownerSVGElement
          ? getComputedStyle(node).fill !== "none"
            ? getComputedStyle(node).fill
            : style.color
          : style.color;
        const className = node.getAttribute("class") || "";
        contrast.push({
          desc:
            node.tagName.toLowerCase() +
            (className.split(" ")[0] ? "." + className.split(" ")[0] : ""),
          fg: colorOf(fg) || String(fg || ""),
          bg: bg,
          size: parseFloat(style.fontSize) || 0,
          bold:
            style.fontWeight === "bold" || parseInt(style.fontWeight, 10) >= 600,
          painted:
            !covered(node) &&
            style.visibility !== "hidden" && style.display !== "none" &&
            parseFloat(style.opacity) > 0.05,
        });
      });
  });
  // R048: every painted string inside the box that carries it. For SVG
  // text the container is the card rect of its nearest card group, or the
  // sheet backdrop for a top-level label; a string whose box crosses its
  // container edge, or sits on another painted string, refuses.
  const overflow = [];
  const TEXT_TOL = 2;
  const svgTextNodes = [];
  document.querySelectorAll("#scene svg text").forEach((node) => {
    const text = String(node.textContent ?? "").trim();
    if (!text) return;
    if (covered(node)) return;
    const NON_VISUAL_SVG = new Set(["title", "desc", "metadata"]);
    if (NON_VISUAL_SVG.has(node.tagName.toLowerCase())) return;
    const style = getComputedStyle(node);
    if (style.visibility === "hidden" || style.display === "none"
        || parseFloat(style.opacity) <= 0.05) return;
    const box = node.getBoundingClientRect();
    if (box.width <= 0 || box.height <= 0) return;
    svgTextNodes.push({ node, text, box });
  });
  const containerBox = (node) => {
    const group = node.closest("g");
    if (group) {
      const rects = Array.from(group.children).filter(
        (child) => child.tagName && child.tagName.toLowerCase() === "rect"
          && !child.getAttribute("data-backdrop")
      );
      if (rects.length) {
        let left = Infinity, top = Infinity, right = -Infinity, bottom = -Infinity;
        rects.forEach((rect) => {
          const r = rect.getBoundingClientRect();
          left = Math.min(left, r.left); top = Math.min(top, r.top);
          right = Math.max(right, r.right); bottom = Math.max(bottom, r.bottom);
        });
        return { left, top, right, bottom };
      }
    }
    const svg = node.ownerSVGElement || node.closest("svg");
    if (!svg) return null;
    const backdrop = svg.querySelector("rect[data-backdrop]");
    const r = (backdrop || svg).getBoundingClientRect();
    return { left: r.left, top: r.top, right: r.right, bottom: r.bottom };
  };
  svgTextNodes.forEach(({ node, text, box }) => {
    const container = containerBox(node);
    if (!container) return;
    const className = node.getAttribute("class") || "";
    const desc = "text" + (className.split(" ")[0] ? "." + className.split(" ")[0] : "");
    const spill = Math.max(
      container.left - TEXT_TOL - box.left,
      container.top - TEXT_TOL - box.top,
      box.right - (container.right + TEXT_TOL),
      box.bottom - (container.bottom + TEXT_TOL)
    );
    if (spill > 0) {
      overflow.push({ desc, text, kind: "container", spill });
    }
  });
  for (let i = 0; i < svgTextNodes.length; i++) {
    for (let j = i + 1; j < svgTextNodes.length; j++) {
      const a = svgTextNodes[i].box, b = svgTextNodes[j].box;
      const w = Math.min(a.right, b.right) - Math.max(a.left, b.left);
      const h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (w <= 0 || h <= 0) continue;
      const smaller = Math.min(a.width * a.height, b.width * b.height);
      const fraction = smaller > 0 ? (w * h) / smaller : 0;
      if (fraction > 0.3) {
        overflow.push({
          desc: "text", kind: "overlap", spill: fraction,
          text: svgTextNodes[i].text + " / " + svgTextNodes[j].text,
        });
      }
    }
  }
  // R048 (HTML blocks alike): every painted HTML string is measured
  // against the box that carries it — the string's own decorated face,
  // the nearest decorated ancestor, or the frame itself — and against
  // its siblings, so a label that bleeds out of a chip or a card
  // refuses too.
  const htmlTextNodes = [];
  document.querySelectorAll("#scene *").forEach((node) => {
    if (node.ownerSVGElement) return;
    const paints = Array.from(node.childNodes).some(
      (child) => child.nodeType === 3 && child.textContent.trim()
    );
    if (!paints) return;
    const style = getComputedStyle(node);
    if (style.visibility === "hidden" || style.display === "none"
        || parseFloat(style.opacity) <= 0.05) return;
    const range = document.createRange();
    range.selectNodeContents(node);
    const box = range.getBoundingClientRect();
    if (box.width <= 0 || box.height <= 0) return;
    htmlTextNodes.push({ node, text: String(node.textContent).trim(), box });
  });
  const hasFace = (node) => {
    if (!node || node.nodeType !== 1) return false;
    const style = getComputedStyle(node);
    if (style.visibility === "hidden" || style.display === "none") return false;
    const bg = style.backgroundColor;
    const opaque = bg !== "transparent" && !/^rgba\(.*,\s*0\s*\)$/.test(bg);
    const border = parseFloat(style.borderTopWidth) > 0
      && style.borderTopStyle !== "none";
    return opaque || border;
  };
  const htmlContainer = (node) => {
    if (hasFace(node)) return node.getBoundingClientRect();
    let parent = node.parentElement;
    while (parent && parent.id !== "scene") {
      if (hasFace(parent)) return parent.getBoundingClientRect();
      parent = parent.parentElement;
    }
    const sceneEl = document.getElementById("scene");
    return sceneEl ? sceneEl.getBoundingClientRect() : null;
  };
  htmlTextNodes.forEach(({ node, text, box }) => {
    const container = htmlContainer(node);
    if (!container) return;
    const className = node.getAttribute("class") || "";
    const desc = node.tagName.toLowerCase() +
      (className ? "." + className.split(" ")[0] : "");
    const spill = Math.max(
      container.left - TEXT_TOL - box.left,
      container.top - TEXT_TOL - box.top,
      box.right - (container.right + TEXT_TOL),
      box.bottom - (container.bottom + TEXT_TOL)
    );
    if (spill > 0) {
      overflow.push({ desc, text, kind: "container", spill });
    }
  });
  for (let i = 0; i < htmlTextNodes.length; i++) {
    for (let j = i + 1; j < htmlTextNodes.length; j++) {
      const a = htmlTextNodes[i].box, b = htmlTextNodes[j].box;
      const w = Math.min(a.right, b.right) - Math.max(a.left, b.left);
      const h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (w <= 0 || h <= 0) continue;
      const smaller = Math.min(a.width * a.height, b.width * b.height);
      const fraction = smaller > 0 ? (w * h) / smaller : 0;
      if (fraction > 0.3) {
        overflow.push({
          desc: "text", kind: "overlap", spill: fraction,
          text: htmlTextNodes[i].text + " / " + htmlTextNodes[j].text,
        });
      }
    }
  }
  // R052: on-screen text density. Each painted block counts the words it
  // carries as its own text nodes — an HTML block by its direct text, an
  // SVG string by its content — so the ceiling measures the skeleton the
  // screen carries, not the containers that wrap it. Hidden blocks do not
  // count: a deep-dive at rest paints nothing.
  const density = [];
  const sceneRoot = document.getElementById("scene");
  if (sceneRoot) {
    const ownText = (node) => {
      let text = "";
      Array.from(node.childNodes).forEach((child) => {
        if (child.nodeType === 3) text += " " + String(child.textContent ?? "");
      });
      return text.trim().replace(/\s+/g, " ");
    };
    sceneRoot.querySelectorAll("*").forEach((node) => {
      const tag = node.tagName.toLowerCase();
      if (tag === "title" || tag === "desc" || tag === "metadata"
          || tag === "style" || tag === "script") return;
      const style = getComputedStyle(node);
      if (style.visibility === "hidden" || style.display === "none"
          || parseFloat(style.opacity) <= 0.05) return;
      if (covered(node)) return;
      const text = ownText(node);
      if (!text) return;
      const className = node.getAttribute("class") || "";
      density.push({
        desc: tag + (className ? "." + className.split(" ")[0] : ""),
        words: text.split(" ").length,
        text: text.slice(0, 80),
      });
    });
  }
  return {
    text: document.body.innerText,
    caption: {
      top: caption.top, bottom: caption.bottom,
      left: caption.left, right: caption.right,
    },
    content: content,
    diagram: diagram,
    chain: chain,
    contrast: contrast,
    overflow: overflow,
    density: density,
    // R053: the detail layer's opacity with every sampled frame — the
    // audit refuses a frame caught blending the two zoom levels.
    detail_opacity: detailEl
      ? parseFloat(getComputedStyle(detailEl).opacity)
      : null,
  };
}"""


async def _capture_chunked(
    pages, times: list[float], chunk_frames: int, sink: dict, on_ready, probe: dict | None = None
) -> None:
    """Capture frames across the pages in bounded chunks, emit in order."""
    size = chunk_frames
    start = 0
    while start < len(times):
        chunk = times[start : start + size]
        buffer: dict = {}

        async def worker(page, items: list) -> None:
            for _index, t in items:
                if probe is not None:
                    probe[_index] = await page.evaluate(AUDIT_PROBE_JS, t)
                await page.evaluate("(t) => window.renderAtTime(t)", t)
                try:
                    buffer[_index] = await page.screenshot(type="png")
                except Exception as exc:
                    if type(exc).__name__ != "TimeoutError":
                        raise
                    # One stalled renderer must not kill the render: the same
                    # screenshot gets one more try before the run fails.
                    buffer[_index] = await page.screenshot(type="png")

        tasks = []
        for position, page in enumerate(pages):
            items = [
                (index, chunk[offset])
                for offset, index in enumerate(range(start, start + len(chunk)))
                if offset % len(pages) == position
            ]
            if items:
                tasks.append(worker(page, items))
        await asyncio.gather(*tasks)
        for index in sorted(buffer):
            sink[index] = buffer[index]
            on_ready(index, sink.pop(index))
        start += size


def _capture_and_pipe(
    base_url: str,
    html_name: str,
    jobs: int,
    times: list[float],
    width: int,
    height: int,
    stdin,
) -> None:
    """Parallel frame capture inside one browser, ordered pipe into FFmpeg."""
    plans = capture_plan(times, jobs)
    active = sum(1 for plan in plans if plan)
    chunk_frames = active * 4

    async def drive() -> None:
        try:
            from playwright.async_api import async_playwright
        except ImportError as exc:
            raise RenderError(
                "playwright is missing; run uv sync --extra explainer-video "
                "and python -m playwright install chromium"
            ) from exc

        async with async_playwright() as playwright:
            browser, pages = await _open_pages(
                playwright, base_url, html_name, active, width, height
            )
            try:
                sink: dict = {}

                def on_ready(index: int, png: bytes) -> None:
                    stdin.write(png)

                await _capture_chunked(pages, times, chunk_frames, sink, on_ready)
            finally:
                await browser.close()

    asyncio.run(drive())


async def _capture_stills(
    base_url: str,
    html_name: str,
    times: list[float],
    width: int,
    height: int,
) -> list[bytes]:
    """Capture the audit stills in time order with one page."""
    stills: list[bytes] = []

    async def drive() -> None:
        try:
            from playwright.async_api import async_playwright
        except ImportError as exc:
            raise RenderError(
                "playwright is missing; run uv sync --extra explainer-video "
                "and python -m playwright install chromium"
            ) from exc

        async with async_playwright() as playwright:
            browser, pages = await _open_pages(
                playwright, base_url, html_name, 1, width, height
            )
            try:

                def on_ready(index: int, png: bytes) -> None:
                    stills.append(png)

                await _capture_chunked(pages, times, 1, {}, on_ready)
            finally:
                await browser.close()

    await drive()
    return stills


async def _capture_audit(
    base_url: str,
    html_name: str,
    times: list[float],
    width: int,
    height: int,
) -> tuple[list[bytes], list[dict]]:
    """The audit capture: stills in time order plus each frame's DOM probe.

    The probe is the leak and layout scan: the text the frame carries and
    the caption and content rectangles the audit gate checks.
    """
    stills: list[bytes] = []
    probe: dict = {}

    async def drive() -> None:
        try:
            from playwright.async_api import async_playwright
        except ImportError as exc:
            raise RenderError(
                "playwright is missing; run uv sync --extra explainer-video "
                "and python -m playwright install chromium"
            ) from exc

        async with async_playwright() as playwright:
            browser, pages = await _open_pages(
                playwright, base_url, html_name, 1, width, height
            )
            try:

                def on_ready(index: int, png: bytes) -> None:
                    stills.append(png)

                await _capture_chunked(pages, times, 1, {}, on_ready, probe)
            finally:
                await browser.close()

    await drive()
    order = sorted(probe)
    return stills, [probe[index] for index in order]


def render(args: argparse.Namespace) -> int:
    html_path = Path(args.html)
    if not html_path.is_file():
        raise RenderError(f"the scene file does not exist: {html_path}")
    root = html_path.resolve().parent
    manifest_path = root / "manifest.json"
    if not manifest_path.is_file():
        raise RenderError(
            f"the scene needs manifest.json next to the page: {manifest_path}"
        )
    load_audit_record(root / "audit.json", html_path, manifest_path)
    server, base_url = serve_project(root)
    ffmpeg = require_ffmpeg()
    try:
        times = frame_times(float(args.duration), int(args.fps))
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        audio = Path(args.audio) if args.audio else None
        if audio is not None and not audio.is_file():
            raise RenderError(f"the audio file does not exist: {audio}")
        command = build_ffmpeg_args(
            ffmpeg,
            out,
            int(args.fps),
            int(args.width),
            int(args.height),
            int(args.crf),
            audio,
        )
        encoder = subprocess.Popen(command, stdin=subprocess.PIPE)
        code = 1
        try:
            assert encoder.stdin is not None
            _capture_and_pipe(
                base_url,
                html_path.name,
                int(args.jobs),
                times,
                int(args.width),
                int(args.height),
                encoder.stdin,
            )
            encoder.stdin.close()
            code = encoder.wait(timeout=600)
        finally:
            if encoder.poll() is None:
                encoder.kill()
        if code != 0:
            raise RenderError("the FFmpeg encoder failed; check the frame stream")
    finally:
        server.shutdown()
        server.server_close()
    print(f"master -> {out} ({len(times)} frames, {args.jobs} pages)", file=sys.stderr)
    return 0


def audit(args: argparse.Namespace) -> int:
    html_path = Path(args.html)
    if not html_path.is_file():
        raise RenderError(f"the scene file does not exist: {html_path}")
    try:
        times = [float(part) for part in str(args.audit).split(",") if part.strip()]
    except ValueError:
        raise RenderError(
            "--audit takes comma-separated positive times, e.g. 4.2,10.3"
        ) from None
    if not times or any(t <= 0 for t in times):
        raise RenderError("--audit takes comma-separated positive times, e.g. 4.2,10.3")
    root = html_path.resolve().parent
    manifest_path = root / "manifest.json"
    if not manifest_path.is_file():
        raise RenderError(
            f"the scene needs manifest.json next to the page: {manifest_path}"
        )
    cap = float(args.max_visual_seconds)
    if cap <= 0:
        raise RenderError(f"--max-visual-seconds must be positive, got {cap}")
    floor = float(args.min_visual_seconds)
    if floor < 0:
        raise RenderError(f"--min-visual-seconds must not be negative, got {floor}")
    empty_cap = float(args.max_empty_space)
    if not 0 < empty_cap <= 1:
        raise RenderError(f"--max-empty-space must be in (0, 1], got {empty_cap}")
    min_distance = int(args.min_hash_distance)
    if not 0 <= min_distance <= 64:
        raise RenderError(f"--min-hash-distance must be in 0-64, got {min_distance}")
    server, base_url = serve_project(root)
    ffmpeg = require_ffmpeg()
    try:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        audit_dir = out.parent / "audit_stills"
        audit_dir.mkdir(parents=True, exist_ok=True)
        # The sheet tiles the stills directory as a sequence: stills left by
        # a previous render would tile into the contact sheet, so the audit
        # starts from an empty directory.
        for stale in audit_dir.glob("*.png"):
            stale.unlink()
        stills, frames = asyncio.run(
            _capture_audit(
                base_url, html_path.name, times, int(args.width), int(args.height)
            )
        )
        for index, png in enumerate(stills):
            (audit_dir / f"{index:04d}.png").write_bytes(png)
        cols = min(4, len(times))
        rows = math.ceil(len(times) / cols)
        command = build_audit_args(ffmpeg, str(audit_dir / "%04d.png"), out, cols, rows)
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode != 0:
            raise RenderError(f"the contact sheet failed: {result.stderr.strip()}")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        spans = scene_spans(manifest)
        visuals = [visual_at(manifest, t) for t in times]
        findings = audit_findings(
            manifest,
            spans,
            times,
            stills,
            [frame["text"] for frame in frames],
            frames,
            cap,
            min_distance,
            visuals,
            floor=floor,
            empty_space_cap=empty_cap,
            ffmpeg=ffmpeg,
        )
        if findings:
            for finding in findings:
                print(f"render_video: {finding}", file=sys.stderr)
            print(
                f"render_video: the audit sheet at {out} is refused; fix the "
                "scenes the findings name before the full render",
                file=sys.stderr,
            )
            return 1
        record = {
            "gate": "passed",
            "html_sha256": hashlib.sha256(html_path.read_bytes()).hexdigest(),
            "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
            "times": times,
            "max_visual_seconds": cap,
            "min_visual_seconds": floor,
            "empty_space_cap": empty_cap,
            "min_hash_distance": min_distance,
            "leak_scan": "passed",
            "layout_check": "passed",
            "contrast_check": "passed",
            "diagram_cut_check": "passed",
            "chain_check": "passed",
            "scanned_frames": len(times),
            "spans": spans,
        }
        write_audit_record(root / "audit.json", record)
    finally:
        server.shutdown()
        server.server_close()
    print(f"audit sheet -> {out} (variety gate passed)", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--html", required=True, help="the scene page to render")
    parser.add_argument("--out", required=True, help="output MP4 or audit JPG path")
    parser.add_argument("--duration", type=float, help="video length in seconds")
    parser.add_argument("--fps", type=int, default=30, help="frames per second 1-120")
    parser.add_argument("--width", type=int, default=1920, help="even, 16-8192")
    parser.add_argument("--height", type=int, default=1080, help="even, 16-8192")
    parser.add_argument("--crf", type=int, default=18, help="H.264 quality 0-51")
    parser.add_argument("--audio", help="mixed WAV to mux into the MP4")
    parser.add_argument(
        "--audit", help="comma-separated still times for a contact sheet"
    )
    parser.add_argument(
        "--max-visual-seconds",
        type=float,
        default=DEFAULT_VISUAL_CAP,
        help="one visual may hold the frame at most this long",
    )
    parser.add_argument(
        "--min-visual-seconds",
        type=float,
        default=DEFAULT_MIN_VISUAL_SECONDS,
        help="one visual may hold the frame at least this long (R013 floor)",
    )
    parser.add_argument(
        "--max-empty-space",
        type=float,
        default=DEFAULT_EMPTY_SPACE_CAP,
        help="a diagram frame may be at most this fraction bare background",
    )
    parser.add_argument(
        "--min-hash-distance",
        type=int,
        default=DEFAULT_MIN_HASH_DISTANCE,
        help=(
            "consecutive audit stills must differ by at least these bits, "
            "except across beats that persist one visual (R043)"
        ),
    )
    parser.add_argument(
        "--jobs",
        type=int,
        default=4,
        help="pages capturing frames in parallel inside one browser 1-16",
    )
    args = parser.parse_args(argv)
    try:
        if args.audit:
            return audit(args)
        if args.duration is None:
            raise RenderError("a full render needs --duration <seconds>")
        return render(args)
    except RenderError as exc:
        print(f"render_video: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
