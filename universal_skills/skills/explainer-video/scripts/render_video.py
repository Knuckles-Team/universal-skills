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
import shutil
import subprocess
import sys
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import page_audit

MAX_DURATION = 3600.0
FPS_RANGE = (1, 120)
SIZE_RANGE = (16, 8192)
CRF_RANGE = (0, 51)
MAX_JOBS = 16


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
                    probe[_index] = await page.evaluate(page_audit.PROBE, t)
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
        findings = page_audit.findings(manifest, frames)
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
            "scanned_frames": len(times),
        }
        write_audit_record(root / "audit.json", record)
    finally:
        server.shutdown()
        server.server_close()
    print(f"audit sheet -> {out} (page audit passed)", file=sys.stderr)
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
