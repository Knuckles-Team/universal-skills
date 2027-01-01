#!/usr/bin/env python3
"""Pack a finished film for its release: two sizes, captions, posters, record.

    film_release.py --project <folder> --film film.mp4 --out release --tag film-1.0.0

The film must have passed its gates, unchanged since. ``text.json`` of the project
holds ``title``, ``summary`` and ``scenes`` (each ``title``, ``seen`` and ``to``, the
last sentence of the scene), which become the text version for people who cannot
watch. The folder ``repository`` holds the three files that the project keeps in
``docs/video``; nothing else of the film is in its history. ``player.json`` holds the
SHA-256 value and size of every file, and ``served``: the sizes a web page copies. A
connector film serves the small size only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import textwrap
from pathlib import Path

import film_gates
import render_video
import world_film
from PIL import Image, ImageDraw

TAG = re.compile(r"film-\d+\.\d+\.\d+")
LARGE, SMALL = "final.mp4", "final-720.mp4"
SOUND = 96_000
#: bytes of the small size of a connector film, of which a site shows about a hundred
SMALL_BYTES = 6_000_000
LINE, LINES = 42, 2


class ReleaseError(RuntimeError):
    """What keeps a film from being released."""


def check_tag(tag: str) -> None:
    """Package releases start on ``v*``, so a film never has such a tag."""
    if not TAG.fullmatch(tag):
        raise ReleaseError(f"FILM_TAG_UNSOUND: {tag!r} is not film-<version>")


def small_rate(seconds: float, limit: int = SMALL_BYTES) -> int:
    """Bits a second for the picture, so that the small file stays below the limit."""
    return int(limit * 8 * 0.95 / seconds) - SOUND


def captions(beats: dict, lead: float) -> str:
    """WebVTT with at most two lines at a time, timed by the spoken words."""
    def stamp(t: float) -> str:
        return f"{int(t // 60):02d}:{t % 60:06.3f}"

    out = ["WEBVTT"]
    for s in beats["sentences"]:
        rows, at = textwrap.wrap(s["text"], LINE), 0
        for i in range(0, len(rows), LINES):
            part = rows[i:i + LINES]
            count = sum(len(r.split()) for r in part)
            start, end = s["words"][at]["start"], s["words"][at + count - 1]["end"]
            at += count
            out.append("\n".join([f"{stamp(start + lead)} --> {stamp(end + lead)}", *part]))
    return "\n\n".join(out) + "\n"


def text_version(text: dict, sentences: list[dict]) -> list[dict]:
    """Every spoken sentence belongs to exactly one scene of the text version."""
    gone = [k for k in ("title", "summary", "scenes") if not text.get(k)]
    if gone:
        raise ReleaseError(f"TEXT_INCOMPLETE: text.json lacks {', '.join(gone)}")
    ids, out, at = [s["id"] for s in sentences], [], 0
    for scene in text["scenes"]:
        if scene.get("to") not in ids[at:] or not scene.get("title") or not scene.get("seen"):
            raise ReleaseError(f"TEXT_INCOMPLETE: scene {scene.get('title')!r} needs title, seen "
                               "and `to`, a sentence after the scene before it")
        end = ids.index(scene["to"]) + 1
        out.append({"title": scene["title"], "seen": scene["seen"],
                    "said": " ".join(s["text"] for s in sentences[at:end])})
        at = end
    if at < len(ids):
        raise ReleaseError(f"TEXT_INCOMPLETE: no scene tells {', '.join(ids[at:])}")
    return out


def play_sign(poster: Path, out: Path) -> None:
    """The poster at the size of a card, with a play sign on it."""
    scale = 4  # drawn large and made smaller, for smooth edges
    with Image.open(poster) as picture:
        card = picture.convert("RGB").resize((960, 540), Image.LANCZOS)
    sign = Image.new("RGBA", (160 * scale, 160 * scale))
    draw = ImageDraw.Draw(sign)
    draw.ellipse([v * scale for v in (4, 4, 156, 156)], fill="#0d2b2ce0", outline="#fbf3dd",
                 width=6 * scale)
    draw.polygon([v * scale for v in (56, 42, 56, 118, 122, 80)], fill="#ffd166")
    sign = sign.resize((160, 160), Image.LANCZOS)
    card.paste(sign, (400, 190), sign)
    card.save(out, quality=84)


def encodings(film: Path, out: Path, connector: bool, seconds: float) -> list[list[str]]:
    """The arguments of each encoder run."""
    def one(name: str, height: int, rate: list[str], sound: str) -> list[str]:
        return ["-i", str(film), "-vf", f"scale=-2:{height}:flags=lanczos", "-c:v", "libx264",
                "-preset", "slow", "-profile:v", "high", *rate, "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", sound, "-movflags", "+faststart", str(out / name)]

    large = one(LARGE, 1080, ["-crf", "22"], "160k")
    if not connector:
        return [large, one(SMALL, 720, ["-crf", "24"], "112k")]
    rate = str(small_rate(seconds))
    log = ["-passlogfile", str(out / "pass")]
    first = ["-i", str(film), "-vf", "scale=-2:720:flags=lanczos", "-c:v", "libx264", "-preset",
             "slow", "-b:v", rate, "-pass", "1", *log, "-an", "-f", "null", "-"]
    return [large, first, one(SMALL, 720, ["-b:v", rate, "-pass", "2", *log], str(SOUND))]


def pack(project: Path, film: Path, out: Path, tag: str, jobs: int = 4) -> dict:
    """Write the assets of one release and return the record."""
    check_tag(tag)
    film_gates.require_pass(project)
    data = {n: world_film.read_json(project / f"{n}.json") for n in ("script", "film", "text")}
    beats = world_film.read_json(project / "assets" / "beats.json")
    scenes = text_version(data["text"], beats["sentences"])
    lead = float(data["film"].get("lead", world_film.LEAD))
    out.mkdir(parents=True, exist_ok=True)
    encoder = render_video.require_ffmpeg()

    def encode(args: list[str]) -> None:
        done = subprocess.run([encoder, "-hide_banner", "-loglevel", "error", "-y", "-threads",
                               str(jobs), *args], check=False)
        if done.returncode:
            raise ReleaseError(f"ENCODER_FAILED: {args[-1]}")

    seconds = world_film.film_end(beats, lead)
    connector = data["script"].get("format") == "connector"
    for args in encodings(film, out, connector, seconds):
        encode(args)
    for left in out.glob("pass*"):
        left.unlink()
    (out / "captions.vtt").write_text(captions(beats, lead), encoding="utf-8")
    at = data["text"].get("poster_at", round(seconds - 0.7, 1))
    encode(["-ss", str(at), "-i", str(film), "-frames:v", "1", "-q:v", "3", "-vf",
            "scale=1280:-2", str(out / "poster.jpg")])
    play_sign(out / "poster.jpg", out / "poster-play.jpg")
    encode(["-i", str(film), "-vf", "fps=1/4,scale=480:-2,tile=8x5", "-frames:v", "1", "-q:v",
            "4", str(out / "audit.jpg")])
    digest = hashlib.sha256()
    for name in ("script", "film"):
        digest.update(json.dumps(data[name], sort_keys=True, separators=(",", ":")).encode())
    stamp = {"digest": digest.hexdigest(), "release_tag": tag}
    kept = {"script": data["script"], "scene": data["film"], "digest": stamp}
    (out / "repository").mkdir(exist_ok=True)
    for name, value in kept.items():
        (out / "repository" / f"{name}.json").write_text(
            json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "digest.json").write_text(json.dumps(stamp, indent=2) + "\n", encoding="utf-8")
    names = [LARGE, SMALL, "captions.vtt", "poster.jpg", "poster-play.jpg", "audit.jpg",
             "digest.json"]
    record = {
        "title": data["text"]["title"], "summary": data["text"]["summary"],
        "seconds": round(seconds), "served": [SMALL] if connector else [LARGE, SMALL],
        "files": {n: {"sha256": hashlib.sha256((out / n).read_bytes()).hexdigest(),
                      "bytes": (out / n).stat().st_size} for n in names},
        "scenes": scenes,
    }
    if connector and record["files"][SMALL]["bytes"] > SMALL_BYTES * 1.1:
        raise ReleaseError(f"FILM_TOO_LARGE: {SMALL} is over {SMALL_BYTES} bytes")
    (out / "player.json").write_text(
        json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project", required=True, help="folder of the film that passed")
    parser.add_argument("--film", required=True, help="the rendered master")
    parser.add_argument("--out", required=True, help="folder for the release files")
    parser.add_argument("--tag", default="film-1.0.0", help="release tag, film-<version>")
    parser.add_argument("--jobs", type=int, default=4, help="encoder threads")
    args = parser.parse_args(argv)
    try:
        pack(Path(args.project), Path(args.film), Path(args.out), args.tag, args.jobs)
    except (ReleaseError, world_film.FilmError, render_video.RenderError) as exc:
        print(f"film_release: {exc}", file=sys.stderr)
        return 1
    record = hashlib.sha256((Path(args.out) / "player.json").read_bytes()).hexdigest()
    print(f"{args.out}: tag {args.tag}, player_sha256 {record}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
