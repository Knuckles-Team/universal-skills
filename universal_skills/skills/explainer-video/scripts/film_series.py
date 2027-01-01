#!/usr/bin/env python3
"""Write connector films from small case files, and build them one after the other.

``write`` reads the repositories of two connectors, never runs them, and writes the
brief, the script, the text version and the film data of one case. ``board`` adds
the voice and a storyboard with one still for each sentence, before anything is
rendered. ``build`` takes one project, of any format, through voice, checks,
gates, render, viewer packs and release files. ``run`` does that for a list of
cases. Both stop at the first step that fails and note the seconds of every step.
``note`` adds the tokens that people or models spent outside. A connector whose
sources have not all loaded gets no film.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

import film_brief
import world_film

HERE = Path(__file__).resolve().parent
NEEDS = ("connector", "with", "question", "contract", "title", "person", "item", "wish",
         "furniture", "ending", "asks", "bubble", "reply", "say", "cues", "systems", "keys", "check", "summary")
#: what a connector film claims, each to be shown by a test before the film is public
CLAIMS = ("read", "key", "join", "answer")
#: how the film ends, and the furniture that this needs: the last picture shows what changed
ENDINGS = {"take": (), "listen": ("armchair", "table")}
END_SEEN = {
    "take": "{who} takes {item} along.",
    "listen": "{who} sits down in an armchair, puts on headphones and listens. "
              "The book lies closed on a small table.",
}
SAYS = ("home", "where", "same", "join", "answer", "after", "close")
JOBS = 6


class SeriesError(RuntimeError):
    """A case, a repository or a step that stops the series."""


def read(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SeriesError(f"CASE_UNREADABLE: {path}: {exc}") from exc


# -- what a connector's repository says ---------------------------------------
def _module(repo: Path, name: str) -> Path | None:
    found = sorted(p for p in repo.glob(f"*/{name}") if not p.parts[-2].startswith("."))
    return found[0] if found else None


def sources_of(repo: Path) -> list[dict]:
    """The declared sources, read from the text of the file; no foreign code runs."""
    path = _module(repo, "connector_sources.py")
    if path is None:
        raise SeriesError(f"NO_SOURCES: {repo.name} declares no sources")
    out = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "source_meta":
            row = {}
            for word in node.keywords:
                try:
                    row[word.arg] = ast.literal_eval(word.value)
                except ValueError:
                    continue
            out.append(row)
    if not out:
        raise SeriesError(f"NO_SOURCES: {repo.name} declares no sources")
    return out


def joining_source(repo: Path, contract: str) -> dict:
    for row in sources_of(repo):
        if any(e.get("contract") == contract for e in row.get("edges") or []):
            return row
    raise SeriesError(f"NO_JOIN_KEY: no source of {repo.name} carries the key {contract!r}")


def question_of(repo: Path, number: str) -> tuple[str, str]:
    """The file and heading of a cross-connector question."""
    for path in sorted(repo.glob("specs/*/spec.md")):
        part = path.read_text(encoding="utf-8").partition("## Cross-connector use cases")[2]
        hit = re.search(rf"^### ({re.escape(number)} .+)$", part, re.M)
        if hit:
            return str(path.relative_to(repo)), hit.group(1)
    raise SeriesError(f"NO_QUESTION: {repo.name} has no cross-connector question {number}")


def loads_of(results: Path) -> dict[str, tuple[int, int]]:
    """``connector -> (loaded, declared)`` from the results of the last load of all sources.

    The file is JSON with ``columns`` and ``rows``; ``source`` is ``<connector>/<source>``.
    Only ``loads`` counts: a source that waits for a setting has not shown anything.
    """
    try:
        data = json.loads(results.read_text(encoding="utf-8"))
        at, said = (data["columns"].index(name) for name in ("source", "result"))
        rows = [(str(row[at]).partition("/")[0], row[said]) for row in data["rows"]]
    except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
        raise SeriesError(f"LOADS_UNREADABLE: {results}: {exc}") from exc
    out: dict[str, tuple[int, int]] = {}
    for name, result in rows:
        done, wanted = out.get(name, (0, 0))
        out[name] = (done + (result == "loads"), wanted + 1)
    return out


def require_loaded(repos: list[str], loads: dict[str, tuple[int, int]]) -> None:
    """No film without proof: every source of every connector in it has loaded."""
    for name in repos:
        done, wanted = loads.get(name, (0, 0))
        if not wanted or done < wanted:
            raise SeriesError(
                f"NOT_LOADED: {name}: {done} of {wanted or '?'} sources loaded; no film without proof"
            )


# -- one case becomes a project -------------------------------------------------
def drawings() -> dict[str, list[str]]:
    """The symbols, colours and kinds of hair that the scene library can draw."""
    world = HERE.parent / "references" / "templates" / "world"
    out = {}
    for name, file, mark in (("icon", "things.js", "export const SYMBOL = {"),
                             ("color", "kit.js", "export const P = {"),
                             ("furniture", "home.js", "export const FURNITURE = {"),
                             ("hair", "people.js", "const HAIR = {")):
        body = (world / file).read_text(encoding="utf-8").split(mark, 1)[1].split("\n}", 1)[0]
        pattern = r"\b(\w+): '#" if name == "color" else r"^  (\w+):"
        out[name] = re.findall(pattern, body, re.MULTILINE)
    return out | {"ending": list(ENDINGS)}


def check_drawn(case: dict) -> None:
    """A name that the library does not know would be drawn as something else."""
    known = drawings()
    used = [("hair", case["person"].get("hair")), ("icon", case["item"].get("icon")),
            ("color", case["item"].get("color")), ("ending", case["ending"])]
    used += [("furniture", name) for name in case["furniture"]]
    if case["item"].get("becomes"):
        used.append(("icon", case["item"]["becomes"]))
    needs = ENDINGS.get(case["ending"], ())
    if missing := [name for name in needs if name not in case["furniture"]]:
        raise SeriesError(f"CASE_INCOMPLETE: this ending needs in furniture: {', '.join(missing)}")
    for s in case["systems"]:
        used += [("icon", s.get("kind")), ("icon", s.get("factIcon")), ("color", s.get("color"))]
    for what, name in used:
        if name not in known[what]:
            raise SeriesError(f"NOT_DRAWN: no {what} {name!r}; choose from {', '.join(known[what])}")


def check_case(case: dict) -> None:
    gone = [k for k in NEEDS if not case.get(k)]
    gone += [f"say.{k}" for k in SAYS if not (case.get("say") or {}).get(k)]
    if gone:
        raise SeriesError(f"CASE_INCOMPLETE: {', '.join(gone)}")
    repos = [s.get("repo") for s in case["systems"]]
    if repos != [case["connector"], case["with"]]:
        raise SeriesError("CASE_INCOMPLETE: systems must be the connector and its partner, in order")
    if set(case["keys"]) != set(repos):
        raise SeriesError("CASE_INCOMPLETE: keys must name the setting of each system's own key")
    check_drawn(case)
    said = {"found": "home", "same": "same", "mark": "same", "join": "join",
            "after": "after"}
    for cue, sentence in said.items():
        word = case["cues"].get(cue, "")
        if word.lower() not in film_brief.plain(case["say"][sentence]):
            raise SeriesError(f"CUE_UNBOUND: {cue!r}: {word!r} is not said in {sentence!r}")


def script_of(case: dict) -> dict:
    """The fixed shape: a question at home, two places, pages that meet, an answer."""
    one, two = (s["name"] for s in case["systems"])
    say = case["say"]
    rows = [
        ("home", "home", say["home"], 1.6),
        ("ask", "home", case["asks"], 1.6),
        ("where", "home", say["where"], 1.5),
        ("agent", "visit", "An agent takes the question and sets out.", 0.8),
        ("visit", "visit", f"It visits {one}, and then {two}.", 1.2),
        ("key", "visit", "Each door has its own key.", 1.3),
        ("page", "visit", "It carries a page home from both.", 1.9),
        ("roots", "below", "Under the house, the two pages meet.", 2.4),
        ("same", "below", say["same"], 1.8),
        ("join", "below", say["join"], 2.8),
        ("answer", "end", say["answer"], 2.0),
        ("after", "end", say["after"], 2.2),
        ("close", "end", say["close"], 3.0),
    ]
    return {"topic": case["connector"], "format": "connector", "style": "world",
            "voice": "af_heart", "speed": 130,
            "sentences": [dict(zip(("id", "shot", "text", "pause"), r, strict=True)) for r in rows]}


def film_of(case: dict) -> dict:
    """What the scene library draws: names and facts only, never code."""
    who = case["person"]
    systems = [{k: v for k, v in s.items() if k != "repo"} | {"mark": case["item"]["mark"],
               "said": film_brief.plain(s["name"])[0]} for s in case["systems"]]
    look = {k: v for k, v in who.items() if k != "name"}
    return {
        "title": case["title"], "format": "connector", "logo": "logo.png", "lead": 1.0,
        "scenes": ["wish", "gather", "meet"],
        "case": {"person": who["name"], "customer": who["name"], "look": look,
                 "family": {"name": who["name"], "asks": who}, "systems": systems,
                 "item": case["item"], "wish": case["wish"],
                 "furniture": case["furniture"], "ending": case["ending"], "question": case["bubble"],
                 "answer": case["reply"], "cues": case["cues"], "memoryName": "Medulla",
                 **{k: case[k] for k in ("questionWidth", "answerWidth") if k in case}},
    }


def text_of(case: dict) -> dict:
    """The text version: what is seen, for people who cannot watch."""
    who, item = case["person"]["name"], case["item"]
    one, two = (s["name"] for s in case["systems"])
    facts = [s["fact"] for s in case["systems"]]
    return {"title": case["title"], "summary": case["summary"], "scenes": [
        {"title": "A question at home", "to": "where",
         "seen": f"{who} stands in a bright room beside a picture of {item['name']}, "
                 f"with a tag: {case['wish']}. The question appears above {who}, "
                 f"then the signs of two places with a question mark."},
        {"title": "Two doors, two keys", "to": "page",
         "seen": f"A small round helper carries the question to two houses, {one} and {two}. "
                 f"Each door has its own key. The helper leaves with two pages: "
                 f"{facts[0]}, and {facts[1]}."},
        {"title": "Two pages meet", "to": "join",
         "seen": f"Under the house {who} hangs both pages on the roots. Both say "
                 f"{item['name']}, {item['mark']}. The pages touch, and green shoots grow."},
        {"title": "The answer", "to": "close",
         "seen": f"Back in the room {who} reads the answer, {' '.join(case['reply'])} "
                 f"{END_SEEN[case['ending']].format(who=who, item=item['name'])} "
                 f"Then a sign shows the names {one}, {two} and Medulla."}]}


def proofs_of(case: dict, roots: dict[str, Path]) -> dict:
    """The test behind each claim; a named test must stand in one of the checkouts."""
    proof = case.get("proof") or {}
    for claim, test in proof.items():
        name = re.compile(rf"\bdef {re.escape(test.split('::')[-1])}\b")
        if claim not in CLAIMS or not any(
                name.search(f.read_text(encoding="utf-8", errors="replace"))
                for root in roots.values() for f in sorted((root / "tests").rglob("*.py"))):
            raise SeriesError(f"NO_PROOF: {claim}: no checkout holds the test {test!r}")
    return proof


def brief_of(case: dict, roots: dict[str, Path]) -> dict:
    """The brief, whose facts quote the two repositories; public only with every proof."""
    proof = proofs_of(case, roots)
    path, heading = question_of(roots[case["connector"]], case["question"])
    facts = [{"says": "The question is declared", "repo": case["connector"], "file": path,
              "quote": heading, "sentences": ["answer", "close"], "claim": "answer"}]
    for name in (case["connector"], case["with"]):
        row = joining_source(roots[name], case["contract"])
        file = str(_module(roots[name], "connector_sources.py").relative_to(roots[name]))
        facts += [
            {"says": f"{name} reads these records", "repo": name, "file": file,
             "quote": f'source_id="{row["source_id"]}"', "sentences": ["agent", "visit", "page"],
             "claim": "read"},
            {"says": f"{name} carries the shared key", "repo": name, "file": file,
             "quote": f'"contract": "{case["contract"]}"', "sentences": ["roots", "same", "join"],
             "claim": "join"},
            {"says": f"{name} has a key of its own", "repo": name, "file": "README.md",
             "quote": case["keys"].get(name, ""), "sentences": ["key"],
             "claim": "key"},
        ]
    for fact in facts:
        claim = fact.pop("claim")
        if claim in proof:
            fact["proof"] = proof[claim]
    lacks = [claim for claim in CLAIMS if claim not in proof]
    names = " and ".join(s["name"] for s in case["systems"])
    return {
        "project": case["connector"], "format": "connector",
        "viewer": f"Somebody who uses {names} at home and has never heard of a connector.",
        "problem": "Two places each know a part, and nobody sees both.",
        "remember": case["say"]["close"],
        "case": {"title": case["title"], "question": case["asks"],
                 "answer": case["say"]["answer"], "origin": "made up for this film"},
        "ideas": [{"idea": "Two systems name the same thing", "sentence": "join",
                   "shown_by": "Two pages show one title and one year, and shoots grow."}],
        "release": {"public": False, "until": f"a test proves: {', '.join(lacks)}"} if lacks
        else {"public": True},
        "story": ["home", "ask", "where", "after"],
        "terms": [], "counts": {}, "facts": facts, "questions": case["check"],
        "material": [{"file": "logo.png", "from": "own"},
                     {"file": "voice", "from": "a local voice"},
                     {"file": "all else", "from": "drawn by the scene library"}],
    }


def write(case_file: Path, roots: dict[str, Path], loads: Path, out: Path,
          draft: bool = False) -> dict:
    """Write one project; a draft shows stills before the proof and is never rendered."""
    case = read(case_file)
    check_case(case)
    repos = [case["connector"], case["with"]]
    for name in repos:
        if name not in roots or not roots[name].is_dir():
            raise SeriesError(f"NO_CHECKOUT: pass --root {name}=<folder>")
    if not draft:
        require_loaded(repos, loads_of(loads))
    files = {"brief": brief_of(case, roots), "script": script_of(case),
             "film": film_of(case), "text": text_of(case)}
    (out / "assets").mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (out / f"{name}.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    return case


def dress(project: Path, assets: Path | None) -> None:
    """The house's own logo and font; the skill ships neither."""
    for name in ("logo.png", "font.woff2"):
        if assets and (assets / name).is_file():
            (project / name).write_bytes((assets / name).read_bytes())


# -- the list -------------------------------------------------------------------
def voice_step(project: Path, voice: list[str]) -> tuple:
    return ("voice", [sys.executable, str(HERE / "narrate.py"), "--script",
                      str(project / "script.json"), "--out-dir", str(project / "assets"), *voice])


def steps_of(project: Path, roots: dict[str, Path], voice: list[str], jobs: int,
             tag: str = "film-1.0.0") -> list[tuple]:
    def call(script: str, *args: str) -> list[str]:
        return [sys.executable, str(HERE / script), *args]

    at, film = str(project), str(project / "film.mp4")
    roots_args = [w for n, p in roots.items() for w in ("--root", f"{n}={p}")]
    return [
        voice_step(project, voice),
        ("brief", call("film_brief.py", "--project", at, *roots_args)),
        ("gates", call("film_gates.py", "--project", at, "--jobs", str(jobs))),
        ("film", call("world_film.py", "film", "--project", at, "--out", film,
                      "--jobs", str(jobs))),
        ("pack", call("cold_viewer.py", "pack", "--project", at, "--film", film,
                      "--out", f"{at}/viewers", "--jobs", str(min(4, jobs)))),
        ("release", call("film_release.py", "--project", at, "--film", film,
                         "--out", f"{at}/release", "--tag", tag, "--jobs", str(jobs))),
    ]


def execute_steps(project: Path, steps: list[tuple], execute=subprocess.run) -> None:
    """Run each step, note its seconds, and stop at the first one that fails."""
    for step, command in steps:
        began = time.monotonic()
        code = execute(command, check=False).returncode
        price(project, step, seconds=round(time.monotonic() - began, 1))
        if code:
            raise SeriesError(f"STEP_FAILED: {project.name}: {step}; nothing after it has run")


def board(project: Path, voice: list[str], jobs: int, execute=subprocess.run) -> Path:
    """One still at the end of each sentence, so that the film is judged before it is rendered."""
    script, sheet = read(project / "script.json"), project / "storyboard.png"
    at = [f"{s['id']}:{film_brief.plain(s['text'])[-1]}+0.5" for s in script["sentences"]]
    stills = [sys.executable, str(HERE / "world_film.py"), "stills", "--project", str(project),
              "--out", str(project / "stills"), "--sheet", str(sheet), "--jobs", str(jobs),
              "--still", *at]
    execute_steps(project, [voice_step(project, voice), ("stills", stills)], execute)
    beats = project / "assets" / "beats.json"
    if beats.is_file():
        lead = float(read(project / "film.json").get("lead", world_film.LEAD))
        print(f"the film lasts {world_film.film_end(read(beats), lead):.0f} s")
    return sheet


def price(project: Path, step: str, **spent: float) -> dict:
    """Add what one step cost to the record of its film."""
    path = project / "price.json"
    book = read(path) if path.is_file() else {"steps": []}
    book["steps"].append({"step": step, **spent})
    for unit in ("seconds", "tokens"):
        book[unit] = round(sum(s.get(unit, 0) for s in book["steps"]), 1)
    path.write_text(json.dumps(book, indent=1) + "\n", encoding="utf-8")
    return book


def run(listing: Path, execute=subprocess.run) -> list[Path]:
    """Build every film of the list in order; the first step that fails ends it."""
    plan, base = read(listing), listing.resolve().parent
    for key in ("films", "roots", "loads", "out"):
        if not plan.get(key):
            raise SeriesError(f"CASE_INCOMPLETE: the list needs `{key}`")
    roots = {n: (base / p).resolve() for n, p in plan["roots"].items()}
    jobs, done = max(1, min(JOBS, int(plan.get("jobs", JOBS)))), []
    for entry in plan["films"]:
        file = (base / entry).resolve()
        project = (base / plan["out"] / read(file).get("connector", file.stem)).resolve()
        began = time.monotonic()
        write(file, roots, (base / plan["loads"]).resolve(), project)
        dress(project, base / plan["assets"] if plan.get("assets") else None)
        price(project, "write", seconds=round(time.monotonic() - began, 1))
        execute_steps(project, steps_of(project, roots, list(plan.get("voice") or []), jobs,
                                        plan.get("tag", "film-1.0.0")), execute)
        done.append(project)
    return done


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["write", "board", "build", "run", "note"])
    parser.add_argument("--case", help="case file of one film, for write")
    parser.add_argument("--list", dest="listing", help="list file, for run")
    parser.add_argument("--loads", help="results of the last load of all sources, JSON with columns and rows")
    parser.add_argument("--root", action="append", default=[], metavar="NAME=FOLDER",
                        help="checkout of a connector; it is only read")
    parser.add_argument("--project", help="project folder, for all but run")
    parser.add_argument("--draft", action="store_true",
                        help="write before the sources have loaded, for stills only")
    parser.add_argument("--assets", help="folder with logo.png and font.woff2, copied for write")
    parser.add_argument("--voice", default="", help="options of narrate.py, in one string")
    parser.add_argument("--tag", default="film-1.0.0", help="release tag, for build")
    parser.add_argument("--jobs", type=int, default=JOBS, help=f"1-{JOBS}")
    parser.add_argument("--step", help="what was done outside, for note")
    parser.add_argument("--seconds", type=float, default=0.0)
    parser.add_argument("--tokens", type=int, default=0)
    args = parser.parse_args(argv)
    try:
        if args.action == "run":
            if not args.listing:
                raise SeriesError("run needs --list")
            for project in run(Path(args.listing)):
                book = read(project / "price.json")
                print(f"{project}: {book['seconds']:.0f} s, {book['tokens']:.0f} tokens")
            return 0
        if not args.project:
            raise SeriesError(f"{args.action} needs --project")
        if args.action == "note":
            if not args.step:
                raise SeriesError("note needs --step")
            price(Path(args.project), args.step, seconds=args.seconds, tokens=args.tokens)
            return 0
        roots = {n: Path(p) for n, _, p in (r.partition("=") for r in args.root)}
        project, jobs = Path(args.project), max(1, min(JOBS, args.jobs))
        if args.action == "board":
            print(board(project, shlex.split(args.voice), jobs))
            return 0
        if args.action == "build":
            execute_steps(project, steps_of(project, roots, shlex.split(args.voice), jobs, args.tag))
            return 0
        if not args.case or not (args.loads or args.draft):
            raise SeriesError("write needs --case, and --loads or --draft")
        write(Path(args.case), roots, Path(args.loads or ""), project, args.draft)
        dress(project, Path(args.assets) if args.assets else None)
    except SeriesError as exc:
        print(f"film_series: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
