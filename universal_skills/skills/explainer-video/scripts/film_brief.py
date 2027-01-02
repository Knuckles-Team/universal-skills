#!/usr/bin/env python3
"""Check the brief and the script of a film before anything is drawn.

    film_brief.py --project <folder> [--root <name>=<checkout> ...]

`brief.json` says who watches, what bothers them, the one sentence to remember,
the case, the ideas and the facts. Every fact quotes the file it comes from, and
the quote must stand in that file. `script.json` holds the spoken sentences.
With `assets/beats.json` present the lengths are checked too.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import narrate

WORDS_PER_SENTENCE = 16
TERM_GAP = 20.0
IDEAS = 3
#: seconds a film of each format lasts, and a chapter where there are chapters
FORMATS = {
    "flagship": {"film": (115.0, 155.0)},
    "connector": {"film": (60.0, 75.0)},
    "walkthrough": {"film": (540.0, 780.0), "chapter": (55.0, 125.0)},
}
#: words that only announce an explanation; the picture has to give it
FILLER = re.compile(
    r"\b(which means|that means|in other words|in plain words|simply|basically|"
    r"and many more|and more|and so on|etc|among others|seamless(?:ly)?|"
    r"powerful|robust|leverage[sd]?|cutting[- ]edge)\b",
    re.IGNORECASE,
)
#: words of the workshop; a film for everybody uses the words of the house
WORKSHOP = re.compile(
    r"\b(api|backend|cluster|database|embedding|endpoint|framework|gateway|graph|ingestion|"
    r"middleware|node|ontology|payload|pipeline|protocol|query|runtime|schema|server|token|"
    r"vector|workflow)s?\b",
    re.IGNORECASE,
)
NUMBERS = {
    name: value
    for value, name in enumerate(
        "zero one two three four five six seven eight nine ten eleven twelve".split()
    )
}
COMMON = frozenset(
    "a an and are as at be both but by for from has have in into is it its not of on "
    "one only or so than that the their them then there they this to was what where "
    "which who why will with you your".split()
)
REQUIRED = ("project", "format", "viewer", "problem", "remember", "case", "ideas",
            "facts", "questions", "material")


class BriefError(RuntimeError):
    """The brief or the script cannot be read."""


def load(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise BriefError(f"cannot read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise BriefError(f"{path} holds no object")
    return data


def plain(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower())


def _squash(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", text)).strip().lower()


def brief_findings(brief: dict, roots: dict[str, Path]) -> list[str]:
    """What the brief leaves open, and every fact its source does not hold."""
    out = [f"BRIEF_INCOMPLETE: `{k}` is missing" for k in REQUIRED if not brief.get(k)]
    if brief.get("format") not in FORMATS:
        out.append(f"BRIEF_INCOMPLETE: format must be one of {', '.join(FORMATS)}")
    if len(brief.get("ideas") or []) > IDEAS and brief.get("format") != "walkthrough":
        out.append(f"TOO_MANY_IDEAS: a film carries at most {IDEAS}")
    for fact in brief.get("facts") or []:
        says = fact.get("says", "?")
        if not all(fact.get(k) for k in ("says", "repo", "file", "quote")):
            out.append(f"FACT_WITHOUT_SOURCE: {says!r} needs repo, file and quote")
            continue
        root = roots.get(fact["repo"])
        if root is None:
            out.append(f"FACT_UNCHECKED: {says!r}: pass --root {fact['repo']}=<folder>")
            continue
        try:
            body = (root / fact["file"]).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            out.append(f"FACT_WITHOUT_SOURCE: {fact['repo']} has no {fact['file']}")
            continue
        if _squash(fact["quote"]) not in _squash(body):
            out.append(f"FACT_NOT_IN_SOURCE: {fact['file']} does not say {fact['quote']!r}")
    for question in brief.get("questions") or []:
        if not question.get("ask") or not question.get("must"):
            out.append("QUESTION_INCOMPLETE: a question needs `ask` and `must`")
    return out


def count_findings(brief: dict, sentences: list[dict]) -> list[str]:
    """One thing has one number, and it is the number in the brief."""
    out = []
    for noun, number in (brief.get("counts") or {}).items():
        for s in sentences:
            tokens = plain(s["text"])
            for before, word in zip(tokens, tokens[1:], strict=False):
                said = NUMBERS.get(before, int(before) if before.isdigit() else None)
                if said is not None and word.rstrip("s") == noun.rstrip("s") and said != number:
                    out.append(
                        f"COUNT_CONTRADICTS: {s['id']}: {said} {word}, the brief has {number}"
                    )
    return out


def sentence_findings(sentences: list[dict]) -> list[str]:
    """Spoken sentences: short, without filler, and never said twice."""
    out, by_shot = [], {}
    for s in sentences:
        name, tokens = s.get("id", "?"), plain(s["text"])
        if not s.get("id") or not s.get("shot"):
            out.append(f"SENTENCE_UNBOUND: {s['text'][:40]!r} needs `id` and `shot`")
        if len(tokens) > WORDS_PER_SENTENCE:
            out.append(f"SENTENCE_TOO_LONG: {name}: {len(tokens)} words")
        filler = FILLER.search(s["text"])
        if filler:
            out.append(f"FILLER_WORDS: {name}: {filler.group(0)!r}")
        content = {w for w in tokens if w not in COMMON}
        for other, had in by_shot.get(s.get("shot"), []):
            if min(len(content), len(had)) >= 3 and (
                len(content & had) / len(content | had) >= 0.6
            ):
                out.append(f"SAID_TWICE: {name} repeats {other}")
        by_shot.setdefault(s.get("shot"), []).append((name, content))
    return out


def word_findings(brief: dict, sentences: list[dict]) -> list[str]:
    """A film for everybody is told without the words of the workshop."""
    if brief.get("format") == "walkthrough":
        return []
    found = ((s.get("id", "?"), WORKSHOP.search(s["text"])) for s in sentences)
    return [f"WORKSHOP_WORD: {name}: {hit.group(0)!r}; say it in the words of the house"
            for name, hit in found if hit]


def proof_findings(brief: dict, sentences: list[dict]) -> list[str]:
    """A public film claims only what a test proves; any other film says that it is private."""
    release = brief.get("release") or {}
    if not isinstance(release.get("public"), bool):
        return ["RELEASE_UNSAID: `release.public` must be true or false"]
    if not release["public"]:
        return [] if release.get("until") else ["RELEASE_UNSAID: a private film needs `until`"]
    proven = {name for fact in brief.get("facts") or [] if fact.get("proof")
              for name in fact.get("sentences") or []}
    free = proven | set(brief.get("story") or [])
    return [f"UNPROVEN: {s['id']}: no fact with a `proof` covers it, and it is not in `story`"
            for s in sentences if s.get("id") not in free]


def term_findings(brief: dict, sentences: list[dict], starts: dict) -> list[str]:
    """A name of ours comes after the thing was shown, and one at a time."""
    out, said = [], []
    order = {s["id"]: i for i, s in enumerate(sentences) if s.get("id")}
    for term in brief.get("terms") or []:
        name, shown = term["name"], term.get("shown")
        first = next((s for s in sentences if name.lower() in plain(s["text"])), None)
        if first is None:
            out.append(f"TERM_UNUSED: {name!r} is never said")
            continue
        if shown not in order:
            out.append(f"TERM_NOT_SHOWN: {name!r} names no sentence that shows it")
        elif order[shown] >= order[first["id"]]:
            out.append(f"TERM_BEFORE_PICTURE: {name!r} is said before {shown!r} shows it")
        said.append((starts.get(first["id"]), name))
    timed = sorted(pair for pair in said if pair[0] is not None)
    for (t0, a), (t1, b) in zip(timed, timed[1:], strict=False):
        if t1 - t0 < TERM_GAP:
            out.append(f"TERMS_TOO_CLOSE: {a!r} and {b!r} are {t1 - t0:.0f} s apart")
    return out


def spoken_chapters(brief: dict, chapters: list[dict]) -> list[dict]:
    """All chapters, or the one that is made `alone`; the others are then only signs."""
    only = brief.get("alone")
    return [c for c in chapters if only in (None, c.get("id"))]


def chapter_findings(brief: dict, script: dict, sentences: list[dict]) -> list[str]:
    """Each chapter begins at a sentence and has questions of its own."""
    chapters = script.get("chapters") or []
    if brief.get("format") != "walkthrough":
        return []
    chapters = spoken_chapters(brief, chapters)
    if not chapters:
        return ["CHAPTERS_MISSING: a walkthrough is made of chapters"]
    out, ids = [], [s.get("id") for s in sentences]
    asked = {q.get("chapter") for q in brief.get("questions") or []}
    places = []
    for c in chapters:
        if c.get("from") not in ids:
            out.append(f"CHAPTER_UNBOUND: {c.get('id')} begins at no sentence")
        else:
            places.append(ids.index(c["from"]))
        if c.get("id") not in asked:
            out.append(f"CHAPTER_UNASKED: {c.get('id')} has no question for a viewer")
        if not c.get("rows"):
            out.append(f"CHAPTER_UNPROVEN: {c.get('id')} names no delivered spec rows")
    if places != sorted(set(places)) or (places and places[0] != 0):
        out.append("CHAPTER_UNBOUND: chapters must cover the script in order")
    return out


def length_findings(brief: dict, script: dict, beats: dict) -> list[str]:
    """The measured voice: the film's length, each chapter's, and each sentence's pace."""
    limits = FORMATS.get(brief.get("format"))
    spoken = beats["sentences"]
    if not limits or not spoken:
        return []
    out = []
    total = float(spoken[-1]["end"]) + float(spoken[-1].get("pause") or 0)
    spans = [] if brief.get("alone") else [("film", total, limits["film"])]
    if "chapter" in limits:
        at = {s.get("id"): float(s["start"]) for s in spoken}
        marks = [(c["id"], at[c["from"]]) for c in spoken_chapters(brief, script.get("chapters") or [])
                 if c.get("from") in at]
        ends = [t for _, t in marks[1:]] + [total]
        spans += [(f"chapter {name}", end - start, limits["chapter"])
                  for (name, start), end in zip(marks, ends, strict=True)]
    for name, seconds, (low, high) in spans:
        if not low <= seconds <= high:
            out.append(f"WRONG_LENGTH: {name} lasts {seconds:.0f} s, wanted {low:.0f}-{high:.0f} s")
    return out + narrate.pace_findings(beats)


def findings(project: Path, roots: dict[str, Path]) -> list[str]:
    brief, script = load(project / "brief.json"), load(project / "script.json")
    sentences = script.get("sentences") or []
    table = project / "assets" / "beats.json"
    beats = load(table) if table.is_file() else None
    starts = {s.get("id"): float(s["start"]) for s in beats["sentences"]} if beats else {}
    out = brief_findings(brief, roots)
    out += sentence_findings(sentences) + count_findings(brief, sentences)
    out += word_findings(brief, sentences) + proof_findings(brief, sentences)
    out += term_findings(brief, sentences, starts)
    out += chapter_findings(brief, script, sentences)
    if beats:
        if [s["text"] for s in beats["sentences"]] != [s["text"] for s in sentences]:
            out.append("VOICE_OUTDATED: the beat table was spoken from another script")
        out += length_findings(brief, script, beats)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project", required=True, help="folder with brief.json")
    parser.add_argument("--root", action="append", default=[], metavar="NAME=FOLDER",
                        help="checkout that the facts of a repository are read from")
    args = parser.parse_args(argv)
    try:
        roots = {n: Path(p) for n, _, p in (r.partition("=") for r in args.root)}
        found = findings(Path(args.project), roots)
    except (BriefError, KeyError) as exc:
        print(f"film_brief: {exc}", file=sys.stderr)
        return 1
    for line in found:
        print(line)
    print(f"film_brief: {len(found)} finding(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
