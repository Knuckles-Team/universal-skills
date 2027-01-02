#!/usr/bin/env python3
"""Write connector films from small case files, and build them one after the other.

``write`` reads the repositories of two connectors, never runs them, and writes the
brief, the script, the text version and the film data of one case. ``board`` adds
the voice and a storyboard with one still for each sentence, before anything is
rendered. ``build`` takes one project, of any format, through voice, checks,
gates, render, viewer packs and release files. ``run`` does that for a list of
cases. ``fill`` turns one short story into a whole case: the question, the record and the
answer are written by people, and everything that the repositories say is looked up. A film
shows the real use of its service: question, answer and records come from one declared use
case, or there is no film. Both stop at the first step that fails and note the seconds of every step.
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
         "furniture", "ending", "asks", "bubble", "reply", "say", "cues", "systems", "keys", "check",
         "summary", "thing", "shows")
#: what a connector film claims, each to be shown by a test before the film is public
CLAIMS = ("read", "key", "join", "answer")
#: how the film ends, and the furniture that this needs: the last picture shows what changed
ENDINGS = {"take": (), "listen": ("armchair", "table"), "sit": ("armchair",), "cheer": (), "call": (),
           "note": ()}
END_SEEN = {
    "take": "{who} takes {item} along.",
    "listen": "{who} sits down in an armchair, puts on headphones and listens. "
              "The book lies closed on a small table.",
    "sit": "{who} sits down in an armchair, holds {item} on the lap and waves.",
    "cheer": "{who} throws both arms up and dances beside {item}.",
    "call": "{who} picks up the phone and tells somebody, with {item} close by.",
    "note": "{who} reaches for the record of {item}, and changes it.",
}
#: how two records show that they mean one thing: the spoken sentence, its cues, and what a
#: stranger must be able to say. A contract with one sign has no name that both pages must share.
SIGNS = {
    "media-library-link": ("Both show one title and one year.", "title", "year",
                           [["title", "name"], ["year"]]),
    "network-edge-link": ("Both show one host name.", "name", "", [["host", "name", "address"]]),
    "workload-inventory-link": ("Both show the name of one host.", "name", "",
                                [["name", "host", "machine"]]),
    "process-instance-link": ("Both show the key of one process.", "key", "",
                              [["key", "name", "process"]]),
    "control-evidence-link": ("Both show the number of one rule.", "number", "",
                              [["number", "rule"]]),
    "incident-timeline-link": ("Both show one ticket number.", "number", "", [["number"]]),
    "service-slo-link": ("Both show the name of one service.", "name", "", [["name", "service"]]),
    "source-citation-link": ("Both show one web address.", "address", "",
                             [["address", "link", "url"]]),
    "workload-identity-link": ("Both show one application ID.", "application", "", [["id", "code", "application"]]),
    "secret-repo-reference": ("Both show the address of one repository.", "address", "",
                              [["address", "repository"]]),
}
#: how a home is set, dealt out in turn so that two neighbours in a series never look alike
STAGE = {"mirror": (False, True), "place": ("wall", "screen", "easel"),
         "sky": ("evening", "morning", "rain", "snow"), "hang": ("level", "up", "down")}
WHERE = ("Two places can help with that.", "There are two places to look.",
         "Two places may know a part of it.", "Two places come to mind.")
CLOSE = ("Ask once, and both places answer.", "One question is enough for both places.",
         "Two places, and one answer.", "Nobody has to search in both places.",
         "Ask one time, and hear from both.")
STORY = ("connector", "title", "person", "hair", "home", "asks", "item", "thing", "wish",
         "shows", "answer", "reply", "after", "ending", "furniture", "found", "acts",
         "know", "told")
#: what a film shows of each record: its kind, where it is declared, and one real field
SHOWN = ("record", "source", "field", "says", "icon", "draws")
#: words that tie nothing to a use case
LOOSE = set("""about also and any anybody are both but can does for from had has have her here him his hold
how into its just more name near not now off one only other our out over point refer same see that the
their them then there these they thing this too two use was were what when where which who whom will
with yes you your""".split())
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
                value = word.value
                try:
                    if word.arg == "edges" and isinstance(value, ast.List):
                        # what a function adds at run time is unknown; the written edges still count
                        value = ast.List([e for e in value.elts if isinstance(e, ast.Dict)], ast.Load())
                    row[word.arg] = ast.literal_eval(value)
                except ValueError:
                    continue
            out.append(row)
    if not out:
        raise SeriesError(f"NO_SOURCES: {repo.name} declares no sources")
    return out


def joining_source(repo: Path, contract: str, wanted: str | None = None) -> dict:
    for row in sources_of(repo):
        if wanted in (None, row.get("source_id")) and any(e.get("contract") == contract for e in row.get("edges") or []):
            return row
    raise SeriesError(f"NO_JOIN_KEY: no source of {repo.name} carries the key {contract!r}")


def question_of(repo: Path, number: str) -> tuple[str, str]:
    """The file and heading of a cross-connector question: ``CQ-2``, or ``CQ-2 <spec folder>``."""
    number, _, folder = number.partition(" ")
    for path in sorted(repo.glob(f"specs/{folder or '*'}/spec.md")):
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


# -- a film shows the real use of its service ------------------------------------
def nouns(text: str) -> set[str]:
    """The words that carry a meaning, without their plural."""
    words = re.findall(r"[a-z]{3,}", re.sub(r"(?<=[a-z])(?=[A-Z])", " ", text).lower())
    return {re.sub(r"(ie|y)$", "i", re.sub(r"(?<=[^s])s$", "", w)) for w in words if w not in LOOSE}


def strings_of(value: object) -> set[str]:
    """Every string inside a declaration; a list of fields in one string counts as its parts."""
    if isinstance(value, dict):
        return set().union(*(strings_of(part) for pair in value.items() for part in pair))
    if isinstance(value, (list, tuple)):
        return set().union(*(strings_of(part) for part in value))
    return {value, *value.split(",")} if isinstance(value, str) else set()


def declared(repo: Path, source: str) -> tuple[str, set[str]]:
    """What a record is called in its repository, and the fields that it really has.

    ``source`` is the id of a declared source, or ``tool:<name>`` for the answer of a tool.
    """
    if source.startswith("tool:"):
        tool = source.removeprefix("tool:")
        for file in sorted(repo.glob("[!.]*/**/*.py")):
            if file.relative_to(repo).parts[0] != "tests":
                body = file.read_text(encoding="utf-8", errors="replace")
                if re.search(rf"\bdef {re.escape(tool)}\b", body):
                    return tool, set(re.findall(r'"(\w+)"', body))
        raise SeriesError(f"NO_USE_CASE: {repo.name} has no tool {tool!r}")
    row = next((r for r in sources_of(repo) if r.get("source_id") == source), None)
    if row is None:
        raise SeriesError(f"NO_USE_CASE: {repo.name} declares no source {source!r}")
    written = {}
    for node in ast.parse(_module(repo, "connector_sources.py").read_text(encoding="utf-8")).body:
        for target in getattr(node, "targets", [getattr(node, "target", None)]):
            if getattr(target, "id", "") in ("SCHEMA_MAPPINGS", "FIELD_SETS"):
                try:
                    written[target.id] = ast.literal_eval(node.value)
                except ValueError:
                    continue
    schema, kind = written.get("SCHEMA_MAPPINGS", {}), str(row.get("record_type", ""))
    fields = strings_of(row) | strings_of(schema.get(kind, schema)) | strings_of(written.get("FIELD_SETS", {}))
    return f"{source} {kind} {row.get('tool', '')}", fields


def check_use(case: dict, roots: dict[str, Path]) -> None:
    """A film shows what its service does for the person who runs it, and nothing in its place.

    The question, the answer and the thing must speak of what the declared use case speaks of,
    each page must show a field that its record has, and the card in the room is one of the two records.
    """
    asked = case.get("questionFrom", case["connector"])
    path, heading = question_of(roots[asked], case["question"])
    body = (roots[asked] / path).read_text(encoding="utf-8").partition(f"### {heading}")[2]
    row = f"{heading} {re.split(r'^#+ ', body, maxsplit=1, flags=re.M)[0]}"
    kinds, called = [], ""
    for system, shown in zip(case["systems"], case["shows"], strict=True):
        name, fields = declared(roots[system["repo"]], shown["source"])
        called += f" {name}"
        flat = re.sub(r"[-_ ]", "", name).lower()
        if not any(re.sub(r"i$", "", word) in flat for word in nouns(shown["record"])):
            kinds.append(f"{shown['record']!r} is no record of {system['repo']}: {name.strip()}")
        if shown["field"] not in fields:
            kinds.append(f"{shown['source']} has no field {shown['field']!r}")
        if system["repo"] != asked and not nouns(name) & nouns(row) and not any(
                w.lower() in row.lower() for w in (system["repo"], system["name"])):
            kinds.append(f"the row names neither {system['repo']} nor its kind of record")
    if case["item"]["icon"] not in [s["icon"] for s in case["shows"]]:
        kinds.append("the card in the room must be one of the two records, not a thing that stands for it")
    known = nouns(heading) | nouns(called)
    for what, words in (("question", case["asks"]), ("answer", case["say"]["answer"]), ("thing", case["thing"])):
        if not nouns(words) & known:
            kinds.append(f"the {what} {words!r} speaks of nothing in the row")
    # the question is open until the second record answers it: the card and the first sentence hold no answer
    seen = nouns(" ".join((case["item"]["name"], case["wish"], case["say"]["home"])))
    told = nouns(f"{case['reply']} {case['say']['answer'].partition(':')[0]}") - nouns(case["asks"])
    if ":" in case["say"]["answer"] and told & seen:
        kinds.append(f"the answer is known before the question: {', '.join(sorted(told & seen))}")
    if kinds:
        raise SeriesError(f"NO_USE_CASE: {case['connector']}: {asked} {heading!r}: {'; '.join(kinds)}")


# -- one case becomes a project -------------------------------------------------
def drawings() -> dict[str, list[str]]:
    """The symbols, colours and kinds of hair that the scene library can draw."""
    world = HERE.parent / "references" / "templates" / "world"
    out = {}
    for name, file, mark in (("icon", "things.js", "export const SYMBOL = {"),
                             ("record", "records.js", "export const RECORD = {"),
                             ("color", "kit.js", "export const P = {"),
                             ("furniture", "home.js", "export const FURNITURE = {"),
                             ("room", "home.js", "export const ROOMS = {"),
                             ("place", "home.js", "export const PLACE = {"),
                             ("view", "home.js", "export const VIEW = {"),
                             ("sky", "home.js", "const OUTSIDE = {"),
                             ("house", "village.js", "export const KIND = {"),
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
    used += [("room", case["room"])] if case.get("room") else []
    used += [(k, v) for k, v in (case.get("stage") or {}).items() if k in ("place", "view", "sky")]
    used += [("house", s["house"]) for s in case["systems"] if s.get("house")]
    if case["item"].get("becomes"):
        used.append(("icon", case["item"]["becomes"]))
    needs = ENDINGS.get(case["ending"], ())
    if missing := [name for name in needs if name not in case["furniture"]]:
        raise SeriesError(f"CASE_INCOMPLETE: this ending needs in furniture: {', '.join(missing)}")
    used += [("record", shown.get("draws")) for shown in case["shows"]]
    for s in case["systems"]:
        used += [("icon", s.get("kind")), ("icon", s.get("factIcon")), ("color", s.get("color"))]
    for what, name in used:
        if name not in known[what]:
            raise SeriesError(f"NOT_DRAWN: no {what} {name!r}; choose from {', '.join(known[what])}")


def lone(case: dict) -> bool:
    """Whether the key is one sign, such as a number, and not a name with a second sign."""
    return case["item"].get("signs") == 1


def check_case(case: dict) -> None:
    gone = [k for k in NEEDS if not case.get(k)]
    gone += [f"say.{k}" for k in SAYS if not (case.get("say") or {}).get(k)]
    if gone:
        raise SeriesError(f"CASE_INCOMPLETE: {', '.join(gone)}")
    repos = [s.get("repo") for s in case["systems"]]
    if repos != [case["connector"], case["with"]]:
        raise SeriesError("CASE_INCOMPLETE: systems must be the connector and its partner, in order")
    if case["with"] not in case["keys"] or not set(case["keys"]) <= set(repos):
        raise SeriesError("CASE_INCOMPLETE: keys must name the setting of each system's own key; "
                          "the door whose key the film shows is that of the partner")
    if case.get("questionFrom", repos[0]) not in repos:
        raise SeriesError("CASE_INCOMPLETE: questionFrom must be one of the two systems")
    for shown in case["shows"]:
        if gone := [k for k in SHOWN if not shown.get(k)]:
            raise SeriesError(f"CASE_INCOMPLETE: shows needs for each system {', '.join(gone)}")
    check_drawn(case)
    if case["ending"] == "note" and not case.get("done"):
        raise SeriesError("CASE_INCOMPLETE: this ending needs `done`, the tag that says what changed")
    said = {"found": "home", "same": "same", "mark": "same", "join": "join",
            "after": "after"}
    if lone(case):
        del said["mark"]
    if case["cues"].get("differs"):
        said["differs"] = "join"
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
        ("key", "visit", "Each door has its own key." if len(case["keys"]) == 2
         else f"{two} opens only with its own key.", 1.3),
        ("page", "visit", "It carries a page home from both.", 1.9),
        ("roots", "below", "Under the house, the two pages meet.", 2.4),
        ("same", "below", say["same"], 1.8),
        ("join", "below", say["join"], 2.8),
        ("answer", "end", say["answer"], 2.0),
        ("after", "end", say["after"], 2.2),
        ("close", "end", say["close"], 3.0),
    ]
    spoken = {s["name"]: s["spoken"] for s in case["systems"] if s.get("spoken")}
    return {"topic": case["connector"], "format": "connector", "style": "world",
            **({"spoken": spoken} if spoken else {}),
            "voice": "af_heart", "speed": 130,
            "sentences": [dict(zip(("id", "shot", "text", "pause"), r, strict=True)) for r in rows]}


def film_of(case: dict) -> dict:
    """What the scene library draws: names and facts only, never code."""
    who = case["person"]
    systems = [{k: v for k, v in s.items() if k not in ("repo", "spoken")} | {"mark": case["item"]["mark"],
               "record": shown["record"], "draws": shown["draws"],
               "said": film_brief.plain(s["name"])[0],
               "open": s["repo"] not in case["keys"]}
               for s, shown in zip(case["systems"], case["shows"], strict=True)]
    look = {k: v for k, v in who.items() if k != "name"}
    return {
        "title": case["title"], "format": "connector", "logo": "logo.png", "lead": 1.0,
        "scenes": ["wish", "gather", "meet"],
        "case": {"person": who["name"], "customer": who["name"], "look": look,
                 "family": {"name": who["name"], "asks": who}, "systems": systems,
                 "item": case["item"] | {"draws": next(
                     (s["draws"] for s in case["shows"] if s["icon"] == case["item"]["icon"]), None)},
                 "wish": case["wish"],
                 "furniture": case["furniture"], "ending": case["ending"], "question": case["bubble"],
                 "answer": case["reply"], "memoryName": "Medulla",
                 "cues": case["cues"] | {"mark": case["cues"].get("mark") or case["cues"]["same"]},
                 **{k: case[k] for k in ("questionWidth", "answerWidth", "room", "stage", "done", "grave") if k in case}},
    }


def text_of(case: dict) -> dict:
    """The text version: what is seen, for people who cannot watch."""
    who, item = case["person"]["name"], case["item"]
    one, two = (s["name"] for s in case["systems"])
    facts = [f"{s['record']}: {s['says']}" for s in case["shows"]]
    signs = item["mark"] if lone(case) else f"{item['name']}, {item['mark']}"
    doors = "Each door has" if len(case["keys"]) == 2 else f"The door of {two} has"
    return {"title": case["title"], "summary": case["summary"], "scenes": [
        {"title": "A question at home", "to": "where",
         "seen": f"{who} stands in a bright room beside a card, {item['name']}, "
                 f"with a tag: {case['wish']}. The question appears above {who}, "
                 f"then the signs of two places with a question mark."},
        {"title": "Two doors, two keys", "to": "page",
         "seen": f"A small round helper carries the question to two houses, {one} and {two}. "
                 f"{doors} its own key. The helper leaves with two pages: "
                 f"{facts[0]}, and {facts[1]}."},
        {"title": "Two pages meet", "to": "join",
         "seen": f"Under the house {who} hangs both pages on the roots. Both say "
                 f"{signs}. The pages touch, and green shoots grow."},
        {"title": "The answer", "to": "close",
         "seen": f"Back in the room {who} reads the answer, {' '.join(case['reply'])} "
                 f"{END_SEEN[case['ending']].format(who=who, item=item['name'])} "
                 f"Then a sign shows the names {one}, {two} and Medulla."}]}


# -- a short story becomes a case ------------------------------------------------
def roles_of(repo: Path) -> dict[str, set[str]]:
    """``contract -> roles`` of every shared key that the repository declares."""
    out: dict[str, set[str]] = {}
    for row in sources_of(repo):
        for edge in row.get("edges") or []:
            if edge.get("contract"):
                out.setdefault(edge["contract"], set()).add(edge.get("role", ""))
    return out


def partners_of(name: str, places: dict, roots: dict[str, Path]) -> list[tuple[str, str]]:
    """Who can really meet this connector, and over which contract.

    A shared contract is not enough: both must make the same ``form`` of its key (a book never
    meets a game), and two references have no anchor between them.
    """
    mine, out = roles_of(roots[name]), []
    for other, place in places.items():
        if other == name or other not in roots or not place.get("key"):
            continue
        theirs = roles_of(roots[other])
        for contract, forms in places[name]["forms"].items():
            shared = set(forms) & set(place["forms"].get(contract, ()))
            roles = mine.get(contract, set()) | theirs.get(contract, set())
            if shared and contract in mine and contract in theirs and roles != {"reference"}:
                out.append((other, contract))
    return out


def asked_between(one: str, two: str, places: dict, roots: dict[str, Path]) -> tuple[str, str]:
    """The declared question of either repository that names the other."""
    for name, other in ((one, two), (two, one)):
        words = (other, places[other]["name"])
        for path in sorted(roots[name].glob("specs/*/spec.md")):
            part = path.read_text(encoding="utf-8").partition("## Cross-connector use cases")[2]
            for number, rest in re.findall(r"^### (CQ-\d+) (.+)$", part, re.M):
                if any(w.lower() in rest.lower() for w in words):
                    return name, f"{number} {path.parent.name}"
    raise SeriesError(f"NO_QUESTION: neither {one} nor {two} asks a question that names the other")


def lines_of(text: str, most: int = 19) -> list[str]:
    """A question in even lines, so that the bubble stays narrow."""
    words, count = text.split(), max(2, -(-len(text) // most))
    if len(words) < 2:
        return [text]
    goal, out = len(text) / count, [""]
    for word in words:
        if out[-1] and len(out[-1]) + len(word) / 2 > goal and len(out) < count:
            out.append("")
        out[-1] = f"{out[-1]} {word}".strip()
    return out


def room_for(words: str, size: int) -> int:
    """The width of a bubble for these words: letters differ, and an M is no i."""
    wide = sum(0.32 if c in " ,.:;!'iljtfr" else 0.88 if c in "mwMW" else 0.7 if c.isupper() else 0.57
               for c in words)
    return round(wide * size) + 84


def look_of(number: int) -> dict:
    """Colours of a person; no two of the first sixty are alike."""
    skins = (("#eab793", ("#3d2a22", "#8c4a25", "#b9b7b2")), ("#8a5a3c", ("#1d1716", "#b9b7b2")),
             ("#c98a5e", ("#1d1716", "#5a3b2a")), ("#f0c8a4", ("#d2a95c", "#8c4a25", "#3d2a22")),
             ("#6b432e", ("#1d1716", "#b9b7b2")))
    tops = ("#3f8f7f", "#a8552f", "#5d5aa8", "#c2923a", "#b04a63", "#3b76a8", "#6d8a3c")
    skin, hairs = skins[number % 5]
    look = {"skin": skin, "hairColor": hairs[(number // 5) % len(hairs)], "top": tops[number % 7],
            "legs": ("#41506f", "#4a3f4d", "#3d4a3f", "#35606b")[number % 4]}
    return look | ({"glasses": "#2a2320"} if number % 4 == 1 else {})


def stage_of(number: int, views: list[str]) -> dict:
    """The set of one film: side, place of the card, view, weather and the hanging of the pages."""
    deal = {key: kinds[number % len(kinds)] for key, kinds in STAGE.items()}
    return deal | {"view": views[number // 2 % len(views)], "hang": STAGE["hang"][number // 3 % 3]}


def fill(story: dict, places: dict, roots: dict[str, Path], number: int = 0) -> dict:
    """The whole case: the story as it was written, and all that can be looked up."""
    if gone := [k for k in STORY if not story.get(k)]:
        raise SeriesError(f"STORY_INCOMPLETE: {', '.join(gone)}")
    one = story["connector"]
    if one not in places or one not in roots:
        raise SeriesError(f"NO_PARTNER: {one} is not among the places")
    found = [p for p in partners_of(one, places, roots) if story.get("with") in (None, p[0])]
    if not found:
        raise SeriesError(f"NO_PARTNER: {one} can meet none of the places with its key")
    two, contract = found[0]
    asked, question = (story["question"] if story.get("question")
                       else asked_between(one, two, places, roots))
    if contract not in SIGNS:
        raise SeriesError(f"CASE_INCOMPLETE: no words for the signs of {contract}")
    same, sign, mark, knows = SIGNS[contract]
    drawn = drawings()
    bubble, reply = lines_of(story["asks"]), [story["reply"]]
    colors = ("lagoon", "berry", "sky", "woodDark", "violet", "leaf", "pink")  # dark enough for words
    shades = [places[n].get("color") or colors[(number + 3 * i) % 7] for i, n in enumerate((one, two))]
    houses = [drawn["house"][(number * 3 + i * 4) % len(drawn["house"])] for i in (0, 1)]
    if len(story["shows"]) != 2:
        raise SeriesError("STORY_INCOMPLETE: shows holds one record of each system")
    who, thing = story["person"], story["thing"]
    systems = [{"repo": n, "name": places[n]["name"], "kind": places[n]["kind"], "house": houses[i],
                **({"spoken": places[n]["spoken"]} if places[n].get("spoken") else {}),
                "fact": story["shows"][i]["says"], "factIcon": story["shows"][i]["icon"], "color": shades[i]}
               for i, n in enumerate((one, two))]
    return {
        "connector": one, "with": two, "question": question, "questionFrom": asked,
        "contract": contract, **({"sources": story["sources"]} if story.get("sources") else {}),
        "keys": {n: places[n]["key"] for n in (one, two) if places[n].get("key")},
        "title": story["title"],
        "summary": f"{story['home']} One question brings the answer from two places.",
        "person": {"name": who, "hair": story["hair"]} | look_of(number),
        "thing": thing, "shows": story["shows"], **{k: story[k] for k in ("done", "grave") if story.get(k)},
        "item": {"icon": story["shows"][0]["icon"]} | story["item"] | {"color": story["item"].get("color") or colors[(number * 2 + 1) % 7]}
        | ({} if mark else {"signs": 1}),
        "wish": story["wish"], "room": drawn["room"][number % len(drawn["room"])],
        "stage": stage_of(number, drawn["view"]) | (story.get("stage") or {}),
        "furniture": story["furniture"], "ending": story["ending"],
        "asks": story["asks"], "bubble": bubble,
        "questionWidth": max(520, *(room_for(words, 60) for words in bubble)),
        "reply": reply, "answerWidth": max(480, room_for(reply[0], 84)),
        "say": {"home": story["home"], "where": story.get("where") or WHERE[number % len(WHERE)],
                "same": same, "join": story.get("join") or f"So both mean the same {thing}.", "answer": story["answer"],
                "after": story["after"], "close": story.get("close") or CLOSE[number % len(CLOSE)]},
        "cues": {"found": story["found"], "same": sign, "join": "same", "after": story["acts"]}
        | ({"mark": mark} if mark else {})
        | ({"differs": story["differs"]} if story.get("differs") else {}),
        "systems": systems,
        "check": [{"ask": f"What does {who} want to know?", "must": [story["know"]]},
                  {"ask": f"How does it know that the two pages mean the same {thing}?",
                   "must": knows},
                  {"ask": "What is the answer?", "must": [story["told"]]}],
    }


def fill_all(stories: Path, places: Path, roots: dict[str, Path], out: Path) -> list[Path]:
    """One case file for each story of a list; a title, a name or a thing used twice is refused."""
    rows, known, done = read(stories)["stories"], read(places)["places"], []
    for what, take in (("title", lambda r: r.get("title")), ("person", lambda r: r.get("person")),
                       ("thing", lambda r: (r.get("item") or {}).get("name"))):
        seen = [take(r) for r in rows]
        if twice := sorted({str(v) for v in seen if seen.count(v) > 1}):
            raise SeriesError(f"ALIKE: {what} used twice: {', '.join(twice)}")
    cases = [fill(row, known, roots, number) for number, row in enumerate(rows)]
    for case in cases:
        try:
            check_case(case)
            check_use(case, roots)
        except SeriesError as exc:
            raise SeriesError(f"{case['connector']}: {exc}") from exc
    out.mkdir(parents=True, exist_ok=True)
    for case in cases:
        done.append(out / f"{case['connector']}.json")
        done[-1].write_text(json.dumps(case, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return done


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
    asked = case.get("questionFrom", case["connector"])
    path, heading = question_of(roots[asked], case["question"])
    facts = [{"says": "The question is declared", "repo": asked, "file": path,
              "quote": heading, "sentences": ["answer", "close"], "claim": "answer"}]
    for name in (case["connector"], case["with"]):
        row = joining_source(roots[name], case["contract"], (case.get("sources") or {}).get(name))
        file = str(_module(roots[name], "connector_sources.py").relative_to(roots[name]))
        facts += [
            {"says": f"{name} reads these records", "repo": name, "file": file,
             "quote": f'source_id="{row["source_id"]}"', "sentences": ["agent", "visit", "page"],
             "claim": "read"},
            {"says": f"{name} carries the shared key", "repo": name, "file": file,
             "quote": f'"contract": "{case["contract"]}"', "sentences": ["roots", "same", "join"],
             "claim": "join"},
        ]
        if name in case["keys"]:
            facts.append({"says": f"{name} has a key of its own", "repo": name, "file": "README.md",
                          "quote": case["keys"][name], "sentences": ["key"], "claim": "key"})
    for fact in facts:
        claim = fact.pop("claim")
        if claim in proof:
            fact["proof"] = proof[claim]
    lacks = [claim for claim in CLAIMS if claim not in proof]
    names = " and ".join(s["name"] for s in case["systems"])
    return {
        "project": case["connector"], "format": "connector",
        "viewer": f"Somebody who uses {names} and has never heard of a connector.",
        "problem": "Two places each know a part, and nobody sees both.",
        "remember": case["say"]["close"],
        "case": {"title": case["title"], "question": case["asks"],
                 "answer": case["say"]["answer"], "origin": "made up for this film"},
        "ideas": [{"idea": "Two systems name the same thing", "sentence": "join",
                   "shown_by": f"Two pages meet, and shoots grow. {case['say']['same']}"}],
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
    check_use(case, roots)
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
    parser.add_argument("action", choices=["fill", "write", "board", "build", "run", "note"])
    parser.add_argument("--stories", help="JSON with `stories`, for fill")
    parser.add_argument("--places", help="JSON with `places`: name, sign, key and key forms, for fill")
    parser.add_argument("--out", help="folder for the case files, for fill")
    parser.add_argument("--case", help="case file of one film, for write")
    parser.add_argument("--list", dest="listing", help="list file, for run")
    parser.add_argument("--loads", help="results of the last load of all sources, JSON with columns and rows")
    parser.add_argument("--root", action="append", default=[], metavar="NAME=FOLDER",
                        help="checkout of a connector; it is only read")
    parser.add_argument("--project", help="project folder, for all but fill and run")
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
        roots = {n: Path(p) for n, _, p in (r.partition("=") for r in args.root)}
        if args.action == "fill":
            if not (args.stories and args.places and args.out):
                raise SeriesError("fill needs --stories, --places and --out")
            for file in fill_all(Path(args.stories), Path(args.places), roots, Path(args.out)):
                print(file)
            return 0
        if not args.project:
            raise SeriesError(f"{args.action} needs --project")
        if args.action == "note":
            if not args.step:
                raise SeriesError("note needs --step")
            price(Path(args.project), args.step, seconds=args.seconds, tokens=args.tokens)
            return 0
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
