#!/usr/bin/env python3
"""Ask somebody who knows nothing what the film says, and check the answers.

    cold_viewer.py pack  --project <folder> --film film.mp4 --out <folder>
    cold_viewer.py check --project <folder> --pack <folder>

`pack` writes three folders, one for each fresh viewer:
    mute/    the pictures only, without captions, and the questions
    words/   the spoken words only, and the same questions
    look/    the pictures as the viewer meets them, and the marks to give
Give each folder to a viewer that has seen nothing else: a person, or any model
that reads pictures, in a new session. It answers in `answer.json` in its folder.
`check` compares the answers with the brief. The answers that the brief expects
are never written into the pack.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import film_gates
import render_video
import world_film
from film_brief import BriefError, load

EVERY = 3.0
PASS_MARK = 4
MARKS = {
    "composition": "Is it clear at once where to look? Is the frame well filled and calm?",
    "clarity": "Does each picture show what happens, without the words?",
    "liveliness": "Do things and people act, or does it look like a slide?",
    "polish": "Is it drawn with care: light, edges, overlaps, text, hands and faces?",
}
ASK = """You see {what} of a short film. You know nothing else about it.
Do not look anything up and do not open any other folder.
Answer from what you see here. If you cannot tell, say "I cannot tell".

{body}

Write `answer.json` in this folder: {shape}
"""


def questions_of(brief: dict) -> list[dict]:
    return [{"id": f"q{i + 1}", **q} for i, q in enumerate(brief.get("questions") or [])]


def _frames(film: Path, out: Path, every: float, width: int) -> int:
    out.mkdir(parents=True)
    command = [render_video.require_ffmpeg(), "-v", "error", "-i", str(film), "-vf",
               f"fps=1/{every},scale={width}:-2", "-q:v", "3", str(out / "%03d.jpg")]
    if subprocess.run(command, check=False).returncode:
        raise world_film.FilmError("cannot take frames from the film")
    return len(list(out.glob("*.jpg")))


def _mute_frames(project: Path, out: Path, end: float, jobs: int) -> int:
    from concurrent.futures import ProcessPoolExecutor

    out.mkdir(parents=True)
    times = [EVERY / 2 + i * EVERY for i in range(int(end / EVERY))]
    with ProcessPoolExecutor(jobs) as pool:
        frames = film_gates.pictures(
            pool, project, [(t, False, True) for t in times], jobs, 2 / 3)
    for i, frame in enumerate(frames):
        frame.save(out / f"{i + 1:03d}.jpg", quality=88)
    return len(frames)


def pack(project: Path, film: Path, out: Path, jobs: int) -> dict:
    brief = load(project / "brief.json")
    manifest = world_film.assemble(project)
    film_gates.require_pass(project)
    shutil.rmtree(out, ignore_errors=True)
    end = world_film.film_end(manifest["beats"], manifest["lead"])
    asked = "\n".join(
        f"{q['id']}: " + (f"(chapter {q['chapter']}) " if q.get("chapter") else "") + q["ask"]
        for q in questions_of(brief)
    )
    shape = '{"viewer": "<who or which model>", "answers": {"q1": "...", ...}}'
    _mute_frames(project, out / "mute" / "frames", end, jobs)
    (out / "mute" / "ASK.txt").write_text(ASK.format(
        what=f"one picture every {EVERY:.0f} seconds, in order and without sound,",
        body=asked, shape=shape), encoding="utf-8")
    (out / "words").mkdir()
    (out / "words" / "words.txt").write_text(
        "\n".join(s["text"] for s in manifest["beats"]["sentences"]) + "\n", encoding="utf-8")
    (out / "words" / "ASK.txt").write_text(ASK.format(
        what="the spoken words, in words.txt,", body=asked, shape=shape), encoding="utf-8")
    _frames(film, out / "look" / "frames", EVERY, 1280)
    marks = "\n".join(f"{name}: {text}" for name, text in MARKS.items())
    (out / "look" / "ASK.txt").write_text(ASK.format(
        what=f"one picture every {EVERY:.0f} seconds",
        body="Judge it like a demanding art director. Give each a mark from 1 (bad) to "
             "5 (I would show it with pride), with your reason and the numbers of the "
             "weakest pictures.\n" + marks,
        shape='{"viewer": "...", "marks": {"composition": {"mark": 1, "why": "...", '
              '"weakest": ["012"]}, ...}}'), encoding="utf-8")
    record = {"digest": film_gates.film_digest(project),
              "film": hashlib.sha256(film.read_bytes()).hexdigest()}
    (out / "pack.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    return record


def answer_findings(brief: dict, answer: dict, who: str) -> list[str]:
    """Every question needs one word of each group that the brief names."""
    given = answer.get("answers") or {}
    out = [] if answer.get("viewer") else [f"VIEWER_UNNAMED: {who}"]
    for q in questions_of(brief):
        text = str(given.get(q["id"], "")).lower()
        missing = [
            group for group in q["must"]
            if not any(re.search(rf"\b{re.escape(word)}", text) for word in group)
        ]
        if missing:
            out.append(
                f"NOT_UNDERSTOOD: {who}: {q['ask']!r}: nothing about "
                + " / ".join(group[0] for group in missing)
            )
    return out


def mark_findings(answer: dict) -> list[str]:
    out = [] if answer.get("viewer") else ["VIEWER_UNNAMED: look"]
    for name in MARKS:
        given = (answer.get("marks") or {}).get(name) or {}
        mark = given.get("mark")
        if not isinstance(mark, int) or not 1 <= mark <= 5 or not given.get("why"):
            out.append(f"MARK_MISSING: {name} needs a mark from 1 to 5 and a reason")
        elif mark < PASS_MARK:
            out.append(f"WEAK_LOOK: {name}: {mark} of 5: {given['why']}")
    return out


def check(project: Path, folder: Path) -> list[str]:
    brief = load(project / "brief.json")
    if load(folder / "pack.json").get("digest") != film_gates.film_digest(project):
        return ["PACK_OUTDATED: the film changed after the viewers saw it"]
    out = []
    for who in ("mute", "words", "look"):
        file = folder / who / "answer.json"
        if not file.is_file():
            out.append(f"NOT_ASKED: no viewer answered {who}")
            continue
        answer = load(file)
        out += mark_findings(answer) if who == "look" else answer_findings(brief, answer, who)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["pack", "check"])
    parser.add_argument("--project", required=True, help="folder with brief.json")
    parser.add_argument("--film", help="the rendered film, for pack")
    parser.add_argument("--pack", help="the folder the viewers answered in, for check")
    parser.add_argument("--out", help="where pack writes")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args(argv)
    project = Path(args.project).resolve()
    try:
        if args.action == "pack":
            if not args.film or not args.out:
                raise BriefError("pack needs --film and --out")
            pack(project, Path(args.film), Path(args.out), max(1, min(12, args.jobs)))
            return 0
        if not args.pack:
            raise BriefError("check needs --pack")
        found = check(project, Path(args.pack))
    except (BriefError, world_film.FilmError, render_video.RenderError) as exc:
        print(f"cold_viewer: {exc}", file=sys.stderr)
        return 1
    for line in found:
        print(line)
    print(f"cold_viewer: {len(found)} finding(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
