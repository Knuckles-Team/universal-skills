#!/usr/bin/env python3
"""Assemble a world film, show its storyboard, and render a moving cut.

A world film plays in one drawn world (`references/templates/world/`). The
project folder holds `film.json` (title, pictures, the case), `script.json`
and the beat table that narrate.py measured. This tool joins them:

    assemble  copy the world next to the data and write manifest.json
    stills    paint full-size frames at named words, plus a contact sheet
    sound     mix the voice, a soft bed and a small sound on each real event
    cut       render any part of the film with its sound, in parallel
    film      render all of it, with chapter marks when the script has chapters

A still is named by what the voice says, never by a guessed second:
`--still door:may+0.9` is 0.9 s after the word "may" of the sentence "door".
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import mix_audio
import render_video

WORLD = Path(__file__).resolve().parent.parent / "references" / "templates" / "world"
LEAD = 1.0
STILL = re.compile(r"^(?P<id>[a-z0-9]+)(?::(?P<word>[A-Za-z0-9]+))?(?P<off>[+-][0-9.]+)?$")
MAX_JOBS = 12
TAIL = 1.6  # seconds the last picture stays after the last word


class FilmError(RuntimeError):
    """The project cannot be assembled or painted; the message says why."""


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise FilmError(f"cannot read {path}: {exc}") from exc


def cue_time(beats: dict, spec: str, lead: float = LEAD) -> float:
    """The second of a cue such as ``door:may+0.9`` in the finished film."""
    match = STILL.match(spec)
    if not match:
        raise FilmError(f"the cue {spec!r} is not sentence[:word][+seconds]")
    sentence = next(
        (s for s in beats["sentences"] if s.get("id") == match["id"]), None
    )
    if sentence is None:
        raise FilmError(f"CUE_UNBOUND: the cue {spec!r} names no sentence of the script")
    start = float(sentence["start"])
    if match["word"]:
        want = match["word"].lower()
        words = [
            w for w in sentence["words"]
            if re.sub(r"[^a-z0-9]", "", w["word"].lower()) == want
        ]
        if not words:
            raise FilmError(f"CUE_UNBOUND: the sentence {match['id']!r} never says {want!r}")
        start = float(words[0]["start"])
    return max(0.0, start + lead + float(match["off"] or 0))


def assemble(project: Path) -> dict:
    """Copy the world beside the data and write the manifest it paints from."""
    film = read_json(project / "film.json")
    manifest = {**film, "beats": read_json(project / "assets" / "beats.json")}
    manifest["lead"] = float(film.get("lead", LEAD))
    script = project / "script.json"
    if script.is_file():
        manifest["chapters"] = read_json(script).get("chapters") or []
    target = project / "world"
    # Write over, never clear first: another run may be painting from here.
    shutil.copytree(WORLD, target, dirs_exist_ok=True)
    for stale in target.rglob("*.js"):
        if not (WORLD / stale.relative_to(target)).is_file():
            stale.unlink()
    shutil.copyfile(WORLD / "world.html", project / "scene.html")
    (project / "manifest.json").write_text(
        json.dumps(manifest, indent=1) + "\n", encoding="utf-8"
    )
    return manifest


# A picture is always drawn whole: a part drawn over an older one has other edge pixels.
BROWSER = ["--force-color-profile=srgb", "--disable-partial-raster"]


def _open(playwright, base_url: str, scale: float = 1.0):
    browser = playwright.chromium.launch(args=BROWSER)
    page = browser.new_page(
        viewport={"width": 1920, "height": 1080}, device_scale_factor=scale
    )
    problems: list[str] = []
    page.on("pageerror", lambda error: problems.append(str(error)))
    page.goto(f"{base_url}/scene.html")
    page.evaluate("() => window.__ASSETS_READY")
    if problems:
        raise FilmError("the world refused to paint: " + "; ".join(problems))
    return browser, page


def _paint(project: str, times: list[float], sink: str, fps: int) -> str:
    """One worker: paint its frames in time order, to PNG files or a segment."""
    from playwright.sync_api import sync_playwright

    server, base_url = render_video.serve_project(Path(project))
    encoder = None
    try:
        with sync_playwright() as playwright:
            browser, page = _open(playwright, base_url.rstrip("/"))
            if fps:
                encoder = subprocess.Popen(
                    [render_video.require_ffmpeg(), "-y", "-v", "error",
                     "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(fps), "-i", "-",
                     "-vf", "scale=out_range=tv:out_color_matrix=bt709",
                     "-colorspace", "bt709", "-color_primaries", "bt709",
                     "-color_trc", "bt709", "-color_range", "tv",
                     "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                     "-pix_fmt", "yuv420p", "-threads", "1", "-g", str(fps), sink],
                    stdin=subprocess.PIPE,
                )
            for index, t in enumerate(times):
                page.evaluate("(t) => window.renderAtTime(t)", t)
                if encoder is None:
                    page.screenshot(path=f"{sink}{index:03d}.png")
                else:
                    assert encoder.stdin is not None
                    encoder.stdin.write(page.screenshot(type="jpeg", quality=96))
            browser.close()
        if encoder is not None:
            assert encoder.stdin is not None
            encoder.stdin.close()
            if encoder.wait(timeout=600):
                raise FilmError("the encoder failed on a segment")
    finally:
        if encoder is not None and encoder.poll() is None:
            encoder.kill()
        server.shutdown()
        server.server_close()
    return sink


def stills(project: Path, out: Path, specs: list[str], jobs: int) -> list[Path]:
    manifest = assemble(project)
    out.mkdir(parents=True, exist_ok=True)
    times = [
        float(s) if re.fullmatch(r"[0-9.]+", s)
        else cue_time(manifest["beats"], s, manifest["lead"])
        for s in specs
    ]
    files = []
    with ProcessPoolExecutor(jobs) as pool:
        waits = [
            pool.submit(_paint, str(project), [t], str(out / f"s{i + 1:02d}-"), 0)
            for i, t in enumerate(times)
        ]
        for i, (wait, spec) in enumerate(zip(waits, specs, strict=True)):
            wait.result()
            name = re.sub(r"[^A-Za-z0-9]+", "-", spec).strip("-")
            files.append(
                (out / f"s{i + 1:02d}-000.png").rename(out / f"{i + 1:02d}-{name}.png")
            )
    return files


POSES = """<!doctype html><body style="margin:0"><script type="module">
import { sheet } from './world/poses.js';
try { sheet(document.body); window.painted = ''; } catch (error) { window.painted = String(error); }
</script>"""


def poses(out: Path | None, ask: str | None = None):
    """Paint every pose of person and agent on one sheet; `ask` is a script for the page."""
    import tempfile

    from playwright.sync_api import sync_playwright

    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        shutil.copytree(WORLD, root / "world")
        (root / "poses.html").write_text(POSES, encoding="utf-8")
        server, base = render_video.serve_project(root)
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(args=BROWSER)
                page = browser.new_page(viewport={"width": 1920, "height": 2500})
                page.goto(f"{base.rstrip('/')}/poses.html")
                page.wait_for_function("() => window.painted !== undefined")
                problem = page.evaluate("() => window.painted")
                if problem:
                    raise FilmError(f"the poses refused to paint: {problem}")
                answer = page.evaluate(ask) if ask else None
                if out:
                    page.screenshot(path=str(out))
                browser.close()
        finally:
            server.shutdown()
            server.server_close()
    return answer


def contact_sheet(files: list[Path], out: Path, columns: int = 3) -> None:
    from PIL import Image

    width, height, gap = 900, 506, 18
    rows = -(-len(files) // columns)
    sheet = Image.new(
        "RGB", (columns * (width + gap) + gap, rows * (height + gap) + gap), "#061b1f"
    )
    for i, file in enumerate(files):
        with Image.open(file) as frame:
            sheet.paste(
                frame.convert("RGB").resize((width, height), Image.Resampling.LANCZOS),
                (gap + (i % columns) * (width + gap), gap + (i // columns) * (height + gap)),
            )
    sheet.save(out)


def film_end(beats: dict, lead: float) -> float:
    """The last second of the film: the last word, its pause and a short rest."""
    last = beats["sentences"][-1]
    return float(last["end"]) + lead + float(last.get("pause") or 0) + TAIL


def sound(project: Path) -> Path:
    """Mix voice, bed and event sounds into assets/mix.wav, in film time."""
    from playwright.sync_api import sync_playwright

    manifest = assemble(project)
    lead = manifest["lead"]
    server, base_url = render_video.serve_project(project)
    try:
        with sync_playwright() as playwright:
            browser, page = _open(playwright, base_url.rstrip("/"))
            events = page.evaluate("() => window.filmEvents")
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
    assets = project / "assets"
    (assets / "events.json").write_text(
        json.dumps([{"kind": e["kind"], "t": max(0.0, e["t"] - lead)} for e in events]),
        encoding="utf-8",
    )
    voice = assets / "voice-mix.wav"
    code = mix_audio.main(
        ["--vo", str(assets / "narration.wav"), "--beats", str(assets / "beats.json"),
         "--events", str(assets / "events.json"), "--bed-gain", "-18", "--bpm", "84",
         "--out", str(voice)]
    )
    if code:
        raise FilmError("the mix failed")
    # The mixer trims silence at the start, so the lead comes after it.
    length = film_end(manifest["beats"], lead)
    mixed = assets / "mix.wav"
    command = [render_video.require_ffmpeg(), "-y", "-v", "error", "-i", str(voice),
               "-af", f"adelay={round(lead * 1000)}:all=1,apad=whole_dur={length:.3f},"
               f"atrim=end={length:.3f},afade=t=out:st={length - 1.2:.3f}:d=1.2",
               str(mixed)]
    if subprocess.run(command, check=False).returncode:
        raise FilmError("placing the mix failed")
    return mixed


def chapter_marks(manifest: dict) -> str | None:
    """FFmpeg metadata with one mark per chapter, or None without chapters."""
    chapters = manifest.get("chapters") or []
    if not chapters or manifest.get("alone"):
        return None
    beats, lead = manifest["beats"], manifest["lead"]
    starts = [0.0] + [cue_time(beats, c["from"], lead) - 0.3 for c in chapters[1:]]
    ends = starts[1:] + [film_end(beats, lead)]
    lines = [";FFMETADATA1"]
    for chapter, start, end in zip(chapters, starts, ends, strict=True):
        title = re.sub(r"([=;#\\\n])", r"\\\1", chapter["title"])
        lines += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={round(start * 1000)}",
                  f"END={round(end * 1000)}", f"title={title}"]
    return "\n".join(lines) + "\n"


def cut(project: Path, out: Path, start: float, end: float, fps: int, jobs: int,
        audio: Path | None, marks: str | None = None) -> None:
    assemble(project)
    count = round((end - start) * fps)
    if count < 1:
        raise FilmError("the cut ends before it begins")
    times = [start + i / fps for i in range(count)]
    work = project / "segments"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir()
    size = -(-count // (jobs * 2))
    parts = [times[i : i + size] for i in range(0, count, size)]
    with ProcessPoolExecutor(jobs) as pool:
        waits = [
            pool.submit(_paint, str(project), part, str(work / f"{i:03d}.mp4"), fps)
            for i, part in enumerate(parts)
        ]
        files = [wait.result() for wait in waits]
    listing = work / "list.txt"
    listing.write_text("".join(f"file '{f}'\n" for f in files), encoding="utf-8")
    command = [render_video.require_ffmpeg(), "-y", "-v", "error",
               "-f", "concat", "-safe", "0", "-i", str(listing)]
    if audio:
        command += ["-ss", f"{start:.3f}", "-t", f"{end - start:.3f}", "-i", str(audio),
                    "-c:a", "aac", "-b:a", "192k"]
    if marks:
        (work / "chapters.txt").write_text(marks, encoding="utf-8")
        command += ["-i", str(work / "chapters.txt"),
                    "-map_metadata", "2" if audio else "1"]
    command += ["-c:v", "copy", "-movflags", "+faststart", str(out)]
    if subprocess.run(command, check=False).returncode:
        raise FilmError("joining the segments failed")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["assemble", "poses", "stills", "sound", "cut", "film"])
    parser.add_argument("--project", help="folder with film.json")
    parser.add_argument("--out", help="stills folder or MP4 path")
    parser.add_argument("--still", nargs="+", default=[], help="sentence[:word][+s]")
    parser.add_argument("--sheet", help="contact sheet path for the stills")
    parser.add_argument("--from", dest="start", help="cue or second the cut begins at")
    parser.add_argument("--to", dest="end", help="cue or second the cut ends at")
    parser.add_argument("--audio", help="mixed WAV of the whole film")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--jobs", type=int, default=6, help=f"1-{MAX_JOBS}")
    args = parser.parse_args(argv)
    project = Path(args.project or ".").resolve()
    jobs = max(1, min(MAX_JOBS, args.jobs))
    try:
        if not args.project and args.action != "poses":
            raise FilmError("--project is needed")
        if args.action == "assemble":
            assemble(project)
        elif args.action == "sound":
            sound(project)
        elif not args.out:
            raise FilmError("--out is needed")
        elif args.action == "poses":
            poses(Path(args.out))
        elif args.action == "stills":
            files = stills(project, Path(args.out), args.still, jobs)
            if args.sheet:
                contact_sheet(files, Path(args.sheet))
        elif args.action == "film":
            from film_gates import require_pass

            manifest = assemble(project)
            require_pass(project)
            cut(project, Path(args.out), 0.0,
                film_end(manifest["beats"], manifest["lead"]), args.fps, jobs,
                sound(project), chapter_marks(manifest))
        else:
            beats = read_json(project / "assets" / "beats.json")
            lead = float(read_json(project / "film.json").get("lead", LEAD))
            begin, end = (
                float(v) if re.fullmatch(r"[0-9.]+", v) else cue_time(beats, v, lead)
                for v in (args.start, args.end)
            )
            cut(project, Path(args.out), begin, end, args.fps, jobs,
                Path(args.audio) if args.audio else None)
    except (FilmError, render_video.RenderError) as exc:
        print(f"world_film: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
