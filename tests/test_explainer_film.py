"""The recipe of a world film: its brief, its gates, its cold viewers, its master.

Every gate has a bad example that must fail and a good one that must pass. The
bad pictures rebuild what the retired sheets looked like: blank cards with
small words, standing still while only the caption changes.
"""

from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

SKILL = (
    Path(__file__).resolve().parent.parent / "universal_skills" / "skills" / "explainer-video"
)
sys.path.insert(0, str(SKILL / "scripts"))

Image = pytest.importorskip("PIL.Image")
ImageDraw = pytest.importorskip("PIL.ImageDraw")

import cold_viewer  # noqa: E402
import film_brief  # noqa: E402
import film_gates as gates  # noqa: E402
import film_release  # noqa: E402
import film_series  # noqa: E402
import narrate  # noqa: E402
import world_film  # noqa: E402

EXAMPLE = SKILL / "references" / "example"


def spoken(*rows: tuple, **more) -> list[dict]:
    return [{"id": i, "shot": s, "text": t, **more} for i, s, t in rows]


def beats_of(sentences: list[dict], seconds: float = 2.0) -> dict:
    spans, at = [], 0.0
    for s in sentences:
        spans.append((at, at + seconds))
        at += seconds + s.get("pause", 0.4)
    return narrate.build_beats(narrate.normalize_sentences(sentences), spans)


# -- brief and script ----------------------------------------------------------
@pytest.mark.spec("US-EXPLAINER-VIDEO-R056")
def test_the_brief_holds_only_facts_that_its_sources_hold(tmp_path: Path) -> None:
    """R056: a fact quotes its file; one thing has one number."""
    (tmp_path / "README.md").write_text("It asks <b>a person</b>\nfirst.\n", encoding="utf-8")
    good = {"says": "a person is asked", "repo": "demo", "file": "README.md",
            "quote": "asks a person first"}
    brief = {k: "x" for k in film_brief.REQUIRED} | {
        "format": "flagship", "ideas": ["one"], "facts": [good],
        "questions": [{"ask": "Who decides?", "must": [["person"]]}],
        "counts": {"doors": 4},
    }
    roots = {"demo": tmp_path}
    assert film_brief.brief_findings(brief, roots) == []
    bad = brief | {"facts": [good | {"quote": "asks nobody"}, {"says": "trust me"}],
                   "ideas": list("abcd"), "viewer": ""}
    joined = "\n".join(film_brief.brief_findings(bad, roots))
    for code in ("FACT_NOT_IN_SOURCE", "FACT_WITHOUT_SOURCE", "TOO_MANY_IDEAS", "`viewer`"):
        assert code in joined
    say = spoken(("a", "s", "It has four doors."))
    assert film_brief.count_findings(brief, say) == []
    say = spoken(("a", "s", "It has five doors."))
    assert "COUNT_CONTRADICTS" in film_brief.count_findings(brief, say)[0]


@pytest.mark.spec("US-EXPLAINER-VIDEO-R056")
def test_the_script_is_spoken_language() -> None:
    """R056: short sentences, no filler, nothing twice, a name after its thing."""
    good = spoken(
        ("shop", "one", "Ida sells seeds from a little shop."),
        ("tree", "two", "What if one door led to all of them?"),
        ("name", "two", "This door is called Mossgate."),
    )
    brief = {"terms": [{"name": "Mossgate", "shown": "tree"}]}
    assert film_brief.sentence_findings(good) == []
    assert film_brief.term_findings(brief, good, {}) == []
    bad = spoken(
        ("long", "one", "The registry projects every capability over the protocol, "
         "the gateway and the peers, which means that nothing is ever lost again."),
        ("again", "one", "Agents fetch answers from systems."),
        ("twice", "one", "So agents fetch the answers from your systems."),
    )
    joined = "\n".join(film_brief.sentence_findings(bad))
    for code in ("SENTENCE_TOO_LONG: long", "FILLER_WORDS: long"):
        assert code in joined
    same = spoken(("a", "one", "Agents fetch fresh answers."),
                  ("b", "one", "The agents fetch fresh answers."))
    assert "SAID_TWICE: b repeats a" in film_brief.sentence_findings(same)[0]
    early = list(reversed(good))
    assert "TERM_BEFORE_PICTURE" in film_brief.term_findings(brief, early, {})[0]
    two = {"terms": [{"name": "Mossgate", "shown": "shop"}, {"name": "door", "shown": "shop"}]}
    close = film_brief.term_findings(two, good, {"tree": 3.0, "name": 8.0})
    assert "TERMS_TOO_CLOSE" in close[0]


@pytest.mark.spec("US-EXPLAINER-VIDEO-R056")
def test_a_public_film_rests_on_tests_and_speaks_the_words_of_the_house() -> None:
    """R056: a claim names its test or the film stays private; no workshop words."""
    say = spoken(("shop", "one", "Ida sells seeds."),
                 ("wait", "two", "A letter waits for a person."))
    fact = {"says": "a letter waits", "sentences": ["wait"]}
    proven = {"release": {"public": True}, "story": ["shop"],
              "facts": [fact | {"proof": "tests/test_letter.py::test_it_waits"}]}
    assert film_brief.proof_findings(proven, say) == []
    bare = film_brief.proof_findings(proven | {"facts": [fact | {"open": "X-R001"}]}, say)
    assert len(bare) == 1 and "UNPROVEN: wait" in bare[0]
    private = {"release": {"public": False, "until": "X-R001 is proven"}, "facts": [fact]}
    assert film_brief.proof_findings(private, say) == []
    for unsaid in ({}, {"release": {"public": False}}):
        assert "RELEASE_UNSAID" in film_brief.proof_findings(unsaid, say)[0]
    flagship = {"format": "flagship"}
    assert film_brief.word_findings(flagship, say) == []
    shop_talk = spoken(("bad", "one", "The gateway queries the knowledge graph."))
    assert "WORKSHOP_WORD: bad" in film_brief.word_findings(flagship, shop_talk)[0]
    assert film_brief.word_findings({"format": "walkthrough"}, shop_talk) == []


@pytest.mark.spec("US-EXPLAINER-VIDEO-R061")
def test_each_format_has_its_length_and_a_walkthrough_has_chapters() -> None:
    """R061: a chapter begins at a sentence, is proven, asked about, and not too long."""
    rows = spoken(*[(f"s{i}", f"shot{i // 8}", f"Thing number {i} happens now.")
                    for i in range(96)], pause=2.0)
    chapters = [{"id": f"c{k}", "title": f"Part {k}", "from": f"s{k * 12}", "rows": ["X-R001"]}
                for k in range(8)]
    brief = {"format": "walkthrough",
             "questions": [{"chapter": c["id"], "ask": "?", "must": [["x"]]} for c in chapters]}
    script, beats = {"chapters": chapters}, beats_of(rows, 5.0)
    assert film_brief.chapter_findings(brief, script, rows) == []
    assert film_brief.length_findings(brief, script, beats) == []
    short = film_brief.length_findings(brief, script, beats_of(rows, 1.0))
    assert "WRONG_LENGTH: film" in short[0] and any("chapter c1" in f for f in short)
    flag = film_brief.length_findings({"format": "flagship"}, {}, beats)
    assert "WRONG_LENGTH: film" in flag[0]
    bare = {"chapters": [{"id": "c0", "title": "x", "from": "nowhere"}]}
    joined = "\n".join(film_brief.chapter_findings({"format": "walkthrough"}, bare, rows))
    for code in ("CHAPTER_UNBOUND", "CHAPTER_UNASKED", "CHAPTER_UNPROVEN"):
        assert code in joined
    assert film_brief.chapter_findings({"format": "walkthrough"}, {}, rows) != []
    marks = world_film.chapter_marks({"beats": beats, "lead": 1.0, "chapters": chapters})
    assert marks is not None and marks.count("[CHAPTER]") == 8 and "title=Part 7" in marks
    assert world_film.chapter_marks({"beats": beats, "lead": 1.0}) is None


@pytest.mark.spec("US-EXPLAINER-VIDEO-R068")
def test_one_chapter_stands_alone() -> None:
    """R068: the chapter that is there is checked as ever; the others are only signs."""
    rows = spoken(*[(f"s{i}", "one", f"Thing number {i} happens now.") for i in range(12)],
                  pause=2.0)
    chapters = [{"id": f"c{k}", "title": f"Part {k}"} for k in range(8)]
    chapters[3] |= {"from": "s0", "rows": ["X-R001"]}
    brief = {"format": "walkthrough", "alone": "c3",
             "questions": [{"chapter": "c3", "ask": "?", "must": [["x"]]}]}
    script, beats = {"chapters": chapters}, beats_of(rows, 5.0)
    assert film_brief.chapter_findings(brief, script, rows) == []
    assert film_brief.length_findings(brief, script, beats) == []
    short = film_brief.length_findings(brief, script, beats_of(rows, 2.0))
    assert len(short) == 1 and "chapter c3" in short[0]
    whole = {k: v for k, v in brief.items() if k != "alone"}
    assert film_brief.chapter_findings(whole, script, rows) != []
    bare = {"chapters": [c | {"from": "nowhere", "rows": []} for c in chapters]}
    joined = "\n".join(film_brief.chapter_findings(brief | {"questions": []}, bare, rows))
    for code in ("CHAPTER_UNBOUND", "CHAPTER_UNASKED", "CHAPTER_UNPROVEN"):
        assert f"{code}: c3" in joined and f"{code}: c1" not in joined
    manifest = {"beats": beats, "lead": 1.0, "chapters": chapters, "alone": "c3"}
    assert world_film.chapter_marks(manifest) is None


# -- what a viewer reads ---------------------------------------------------------
def sample(t: float, *texts: dict, caption=None, screens=()) -> dict:
    base = {"px": 40.0, "box": [0, 0, 400, 60], "caption": False, "screen": False}
    return {"t": t, "caption": caption, "screens": list(screens),
            "texts": [base | {"id": i + 1} | x for i, x in enumerate(texts)]}


def held(seconds: float, *texts: dict, **more) -> list[dict]:
    return [sample(i * gates.STEP, *texts, **more) for i in range(int(seconds / gates.STEP))]


@pytest.mark.spec("US-EXPLAINER-VIDEO-R057")
def test_text_is_large_rare_and_for_people() -> None:
    """R057: size, amount, caption and machine words, each with both examples."""
    assert gates.size_findings(held(3, {"text": "Orders"})) == []
    assert "TEXT_TOO_SMALL" in gates.size_findings(held(3, {"text": "Orders", "px": 18.0}))[0]
    # A word that grows into its place is a passage, not small text.
    assert gates.size_findings(held(0.75, {"text": "Orders", "px": 18.0})) == []
    small_screen = {"id": 9, "name": "a.png", "px": 20.0, "words": 4}
    assert "a.png" in gates.size_findings(held(3, screens=[small_screen]))[0]

    assert gates.word_findings(held(3, {"text": "Two orders are late"})) == []
    wall = {"text": " ".join(f"word{i}" for i in range(20))}
    assert "TOO_MANY_WORDS: 20" in gates.word_findings(held(3, wall))[0]
    page = {"id": 9, "name": "a.png", "px": 40.0, "words": 36}
    assert "SCREEN_TOO_SHORT" in gates.word_findings(held(3, screens=[page]))[0]
    assert gates.word_findings(held(7, screens=[page])) == []

    box = [0, 900, 800, 1000]
    assert "UNDER_CAPTION" in gates.caption_findings(
        held(3, {"text": "x", "box": [10, 950, 200, 990]}, caption=box))[0]
    assert gates.caption_findings(held(3, {"text": "x"}, caption=box)) == []

    bad = ["docs/specs/core.md", "see /opt/demo/bin", "graph_search", "DEMO-CORE-R001",
           "3f5a9c7e2b8d1406", "https://example.org"]
    assert len(gates.machine_findings(bad)) == len(bad)
    good = ["Two orders are waiting.", "Which orders are waiting, and why?", "and/or", "Wednesday"]
    assert gates.machine_findings(good) == []
    command = 'demo install "demo[web]" demo.toml'
    assert gates.machine_findings([command[:30], command], [command]) == []


@pytest.mark.spec("US-EXPLAINER-VIDEO-R057")
def test_contrast_is_measured_on_the_painted_picture() -> None:
    """R057: letters against what is really behind them, gradients included."""
    def ratio(letter: str) -> float | None:
        plain = Image.new("RGB", (200, 60), "#1b2a3a")
        with_text = plain.copy()
        ImageDraw.Draw(with_text).rectangle((40, 20, 120, 40), fill=letter)
        return gates.text_contrast(with_text, plain, (0, 0, 200, 60))

    assert ratio("#ffffff") > 10
    assert ratio("#3a4a5c") < gates.MIN_CONTRAST
    assert ratio("#1b2a3a") is None


# -- what a viewer sees ------------------------------------------------------------
def cards(shift: float = 0.0, size=(480, 270)) -> object:
    """A sheet as the retired films had it: blank cards, no drawn thing."""
    frame = Image.new("RGB", size, "#eef3f2")
    draw = ImageDraw.Draw(frame)
    w, h = size
    for i in range(6):
        x, y = w * (0.05 + 0.31 * (i % 3)) + shift, h * (0.1 + 0.42 * (i // 3))
        draw.rectangle((x, y, x + w * 0.28, y + h * 0.36), fill="white", outline="#0b6fa8")
    return frame


def garden(at: float = 0.0, size=(480, 270), hue: str = "#b3202f") -> object:
    """Drawn things of many forms; `at` moves one of them."""
    frame = Image.new("RGB", size, "#24465c")
    draw = ImageDraw.Draw(frame)
    for i in range(90):
        x, y = (i * 61) % size[0], (i * 37) % size[1]
        r = size[0] * (0.02 + 0.012 * (i % 4))
        draw.ellipse((x - r, y - r, x + r, y + r), fill=["#3cc46a", "#f6a21a", "#a8673a"][i % 3])
    x = size[0] * (0.2 + 0.5 * at)
    draw.ellipse((x, size[1] * 0.3, x + size[0] * 0.2, size[1] * 0.7), fill=hue)
    return frame


@pytest.mark.spec("US-EXPLAINER-VIDEO-R058")
def test_a_picture_that_stands_still_is_refused() -> None:
    """R058: nothing rests over four seconds or for a fifth of the film."""
    frozen, numbers = gates.still_findings([cards(size=gates.SMALL)] * 60, gates.STEP)
    assert len(frozen) == 2 and numbers["still_share"] == 1.0
    lively = [garden(0.5 + 0.5 * math.sin(i / 2), gates.SMALL) for i in range(60)]
    assert gates.still_findings(lively, gates.STEP)[0] == []
    # Five seconds of rest in a lively film is still one finding.
    rest = lively[:30] + [lively[30]] * 22 + lively * 3
    assert ["STANDS_STILL" in f for f in gates.still_findings(rest, gates.STEP)[0]] == [True]


@pytest.mark.spec("US-EXPLAINER-VIDEO-R058")
def test_blank_cards_are_no_content() -> None:
    """R058: bigger boxes do not help; only drawn things count as content."""
    empty, _ = gates.ink_findings([("sheet", cards())])
    assert "NOTHING_DRAWN" in empty[0]
    assert gates.ink(Image.new("RGB", (480, 270), "white")) == 0.0
    drawn, numbers = gates.ink_findings([("garden", garden())])
    assert drawn == [] and numbers["least_ink"] >= gates.MIN_INK


@pytest.mark.spec("US-EXPLAINER-VIDEO-R058")
def test_neighbours_are_not_one_picture_with_other_words() -> None:
    """R058: two sheets of the same boxes are one picture."""
    same = [("one", cards()), ("two", cards(3.0))]
    assert "SAME_PICTURE" in gates.sameness_findings(same)[0]
    assert gates.sameness_findings([("one", cards()), ("two", garden())]) == []


# -- the fresh viewers ---------------------------------------------------------------
BRIEF = {"questions": [
    {"ask": "What is the problem?", "must": [["piece", "part"], ["answer"]]},
    {"ask": "Who decides?", "must": [["person", "ida"]]},
]}


@pytest.mark.spec("US-EXPLAINER-VIDEO-R059")
def test_a_wrong_answer_or_a_weak_mark_sends_the_film_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R059: three fresh viewers, named, on this very film."""
    right = {"viewer": "a", "answers": {
        "q1": "Every list has a piece, none has the answer.", "q2": "Ida does."}}
    assert cold_viewer.answer_findings(BRIEF, right, "mute") == []
    wrong = {"viewer": "a", "answers": {"q1": "I cannot tell.", "q2": "The machine."}}
    found = cold_viewer.answer_findings(BRIEF, wrong, "mute")
    assert len(found) == 2 and "NOT_UNDERSTOOD: mute" in found[0]
    marks = {n: {"mark": 4, "why": "clear"} for n in cold_viewer.MARKS}
    assert cold_viewer.mark_findings({"viewer": "b", "marks": marks}) == []
    weak = marks | {"polish": {"mark": 3, "why": "hands"}, "clarity": {"mark": 5}}
    joined = "\n".join(cold_viewer.mark_findings({"marks": weak}))
    for code in ("WEAK_LOOK: polish", "MARK_MISSING: clarity", "VIEWER_UNNAMED"):
        assert code in joined

    monkeypatch.setattr(gates, "film_digest", lambda project: "now")
    (tmp_path / "brief.json").write_text(json.dumps(BRIEF), encoding="utf-8")
    (tmp_path / "pack.json").write_text('{"digest": "before"}', encoding="utf-8")
    assert "PACK_OUTDATED" in cold_viewer.check(tmp_path, tmp_path)[0]
    (tmp_path / "pack.json").write_text('{"digest": "now"}', encoding="utf-8")
    assert len(cold_viewer.check(tmp_path, tmp_path)) == 3
    for who, answer in (("mute", right), ("words", right),
                        ("look", {"viewer": "b", "marks": marks})):
        (tmp_path / who).mkdir()
        (tmp_path / who / "answer.json").write_text(json.dumps(answer), encoding="utf-8")
    assert cold_viewer.check(tmp_path, tmp_path) == []


@pytest.mark.spec("US-EXPLAINER-VIDEO-R060")
def test_the_master_is_rendered_only_from_the_film_that_passed(tmp_path: Path) -> None:
    """R060: no record, a failed record and a changed film refuse."""
    (tmp_path / "world").mkdir()
    (tmp_path / "manifest.json").write_text("{}", encoding="utf-8")
    (tmp_path / "scene.html").write_text("<html></html>", encoding="utf-8")
    record = tmp_path / "gates.json"
    with pytest.raises(world_film.FilmError, match="no gates.json"):
        gates.require_pass(tmp_path)
    digest = gates.film_digest(tmp_path)
    record.write_text(json.dumps({"passed": False, "digest": digest}), encoding="utf-8")
    with pytest.raises(world_film.FilmError, match="did not pass"):
        gates.require_pass(tmp_path)
    record.write_text(json.dumps({"passed": True, "digest": digest}), encoding="utf-8")
    gates.require_pass(tmp_path)
    (tmp_path / "manifest.json").write_text('{"title": "x"}', encoding="utf-8")
    with pytest.raises(world_film.FilmError, match="changed after the gates"):
        gates.require_pass(tmp_path)


# -- how it is drawn ------------------------------------------------------------------
def drawn(seconds: float, **faults) -> list[dict]:
    return [{"t": i * gates.STEP, **faults} for i in range(int(seconds / gates.STEP))]


@pytest.mark.spec("US-EXPLAINER-VIDEO-R063")
def test_figures_act_and_nothing_is_drawn_carelessly() -> None:
    """R063: a fault that lasts refuses; a passage and an acting figure pass."""
    for code, field, fault, passage in (
        ("TEXT_OVER_EDGE", "over", [3, "Tuesday"], 0.5),
        ("SIGN_TIGHT", "tight", [3, "Camunda"], 0.5),
        ("TEXT_COVERED", "covered", [3, "Stock"], 0.5),
        ("FACE_COVERED", "faces", ["agent 1", "letter"], 0.5),
        ("FLOATS_BESIDE", "loose", ["agent 1", "page"], 1.0),
    ):
        found = gates.drawing_findings(drawn(2, **{field: [fault]}))
        assert len(found) == 1 and found[0].startswith(code) and fault[1] in found[0]
        assert gates.drawing_findings(drawn(passage, **{field: [fault]})) == []

    def cut(seconds: float, step: float) -> list[dict]:
        return [{"t": t, "cut": [["letter 1", -40 + step * i, 700]]}
                for i, t in enumerate(k * gates.STEP for k in range(int(seconds / gates.STEP)))]

    # Something that stands cut refuses; something that walks out of the picture passes.
    assert "CUT_BY_EDGE: 'letter 1'" in gates.cut_findings(cut(3, 0))[0]
    assert gates.cut_findings(cut(3, 30)) == [] == gates.cut_findings(cut(1, 0))

    def figure(seconds: float, every: float) -> list[dict]:
        return [{"t": t, "rigs": [["person 1", [0, 60 * (int(t / every) % 2), 4]]]}
                for t in (i * gates.STEP for i in range(int(seconds / gates.STEP)))]

    assert gates.pose_findings(figure(30, 5)) == []
    assert "SAME_POSE: person 1" in gates.pose_findings(figure(30, 12))[0]
    # A figure that leaves the picture starts again when it comes back.
    away = figure(6, 99) + [{"t": 6.0}] + [s | {"t": s["t"] + 7} for s in figure(6, 99)]
    assert gates.pose_findings(away) == []


@pytest.mark.spec("US-EXPLAINER-VIDEO-R063")
def test_the_page_reports_each_planted_drawing_fault() -> None:
    """R063: the probe finds the planted faults on a real page, and only those."""
    sync = pytest.importorskip("playwright.sync_api")
    figure = ('<g data-rig="agent" data-pose="1,2"><rect x="400" y="300" width="200" height="400" fill="#088"/>'
              '<rect x="450" y="340" width="100" height="100" fill="#fff" data-face="1"/>{held}</g>')
    sign = '<g><rect x="900" y="300" width="300" height="100" fill="#fff"/><text x="920" y="365" font-size="48">{word}</text></g>'
    sheet = '<g data-thing="page"{more}><rect x="{x}" y="{y}" width="80" height="100" fill="#eee"/></g>'
    board = ('<g data-sign="1" transform="translate(-500 300)"><rect x="900" y="300" width="160" height="100" fill="#fff"/>'
             '<text x="980" y="365" font-size="48" text-anchor="middle">{word}</text></g>')
    clean = (figure.format(held=sheet.format(more=' data-held="1"', x=470, y=480)) + sign.format(word="Stock")
             + sheet.format(more="", x=1500, y=800) + sheet.format(more=' data-rest="1"', x=610, y=600)
             + '<g data-light="1"><rect x="900" y="300" width="60" height="100" fill="#ff8"/></g>'
             # a figure cut at the waist, and a page of which little is left
             + '<g data-rig="person"><rect x="100" y="800" width="120" height="400" fill="#a60"/></g>'
             + sheet.format(more=' data-rest="1"', x=-60, y=100)
             + board.format(word="Mail"))
    planted = (figure.format(held=sheet.format(more=' data-held="1"', x=460, y=350))
               + '<g data-rig="agent" data-pose="3"><rect x="1300" y="700" width="100" height="100" fill="#fff" data-face="1"/>'
               '<g data-limb="1"><path d="M1290 760L1345 750" stroke="#088" stroke-width="24"/></g></g>'
               + sign.format(word="Delivery on Tuesday") + sheet.format(more="", x=610, y=500)
               + '<rect x="900" y="300" width="60" height="100" fill="#444"/>'
               # a second sign of which only the first letter is left
               + f'<g transform="translate(0 400)">{sign.format(word="Stock")}</g>'
               + '<rect x="948" y="700" width="200" height="100" fill="#444"/>'
               + sheet.format(more=' data-rest="1"', x=-20, y=100)
               + '<g data-rig="person"><rect x="1840" y="800" width="120" height="200" fill="#a60"/></g>'
               + board.format(word="Mmmi")  # inside its sign, but without air beside it
               + '<text x="1840" y="60" font-size="48">Mail</text>')
    page_html = ('<style>body{{margin:0}}</style><svg width="1920" height="1080">{}<g id="caption" opacity="0">'
                 '<rect width="9" height="9"/></g></svg><script>window.renderAtTime = () => {{}}</script>')
    try:
        with sync.sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(viewport={"width": 1920, "height": 1080})
            seen = []
            for body in (clean, planted):
                page.set_content(page_html.format(body))
                seen.append(page.evaluate(gates.PROBE, 0.0))
            browser.close()
    except sync.Error as exc:
        if "Executable doesn't exist" in str(exc):
            pytest.skip("no Chromium on this host")
        raise
    fields = ("over", "covered", "faces", "loose")
    assert [seen[0][f] for f in fields] == [[], [], [], []]
    assert (seen[0]["tight"], [x[1] for x in seen[1]["tight"]]) == ([], ["Mmmi"])
    assert [[x[1] for x in seen[1][f]] for f in fields] == [
        ["Delivery on Tuesday"], ["Delivery on Tuesday", "Stock"], ["page", "arm"], ["page"]]
    assert seen[0]["cut"] == []
    assert sorted(x[0].split()[0] for x in seen[1]["cut"]) == ["Mail", "page", "person"]
    assert seen[0]["rigs"] == [["agent 1", [1, 2]]]


@pytest.mark.spec("US-EXPLAINER-VIDEO-R063")
def test_every_pose_keeps_the_face_free_and_the_arm_whole(tmp_path: Path) -> None:
    """R063: no arm or thing lies over a face, no arm has a gap, no hair closes under a chin."""
    sync = pytest.importorskip("playwright.sync_api")
    ask = """() => Array.from(document.querySelectorAll('[data-rig]')).map((rig) => {
      const f = rig.querySelector('[data-face]').getBoundingClientRect();
      const over = [[0.5, 0.5], [0.3, 0.42], [0.7, 0.42], [0.5, 0.72], [0.12, 0.5], [0.9, 0.5]].filter(([a, b]) => {
        const all = document.elementsFromPoint(f.left + f.width * a, f.top + f.height * b);
        const at = all.findIndex((e) => e.hasAttribute('data-face'));
        return all.slice(0, Math.max(0, at)).some((e) => e.closest('[data-limb], [data-thing]')); }).length;
      const torn = Array.from(rig.querySelectorAll('[data-limb] > path')).filter((p) => p.getTotalLength() < 1 || /NaN/.test(p.getAttribute('d'))).length;
      const beard = rig.dataset.rig === 'person' && [0.35, 0.5, 0.65].some((a) => {
        const top = document.elementsFromPoint(f.left + f.width * a, f.bottom + 4).find((e) => rig.contains(e));
        return top && top.closest('[data-hair]'); });
      return [rig.dataset.rig, over, torn, beard ? 1 : 0]; })"""
    try:
        answer = world_film.poses(tmp_path / "poses.png", ask)
    except sync.Error as exc:
        if "Executable doesn't exist" in str(exc):
            pytest.skip("no Chromium on this host")
        raise
    assert sum(rig == "person" for rig, *_ in answer) >= 12
    assert sum(rig == "agent" for rig, *_ in answer) >= 18
    assert [row for row in answer if any(row[1:])] == []
    with Image.open(tmp_path / "poses.png") as sheet:
        assert sheet.size == (1920, 2500)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R061")
def test_no_sentence_is_hurried(tmp_path: Path) -> None:
    """R061: one hurried sentence refuses; the voice says it again more slowly."""
    rows = spoken(("a", "s", "One two three four five."), ("b", "s", "Six seven eight nine ten."))
    beats = beats_of(rows, 2.0)
    assert narrate.pace_findings(beats) == []
    # The average of the film is calm; the second sentence alone is not.
    beats["sentences"][0]["end"] += 5
    beats["sentences"][1]["end"] = beats["sentences"][1]["start"] + 1.5
    found = narrate.pace_findings(beats)
    assert len(found) == 1 and "TOO_FAST: 200" in found[0] and "Six" in found[0]

    asked: list[int] = []
    wav = tmp_path / "one.wav"

    def say(speed: int) -> None:  # five words that come out a third faster than asked
        asked.append(speed)
        narrate._write_pcm_wav(wav, b"\0\0" * int(1000 * 60 * 5 / (speed * 1.33)), 1000)

    narrate.speak_calmly(say, rows[0]["text"], wav, 150)
    assert asked[0] == 150 and len(asked) == 2 and asked[1] * 1.33 <= narrate.CALM
    asked.clear()
    narrate.speak_calmly(say, rows[0]["text"], wav, 110)
    narrate.speak_calmly(say, rows[0]["text"], wav, 220)
    assert asked == [110, 220]  # a calm sentence and a speed asked for stay


# -- the worked example, painted ------------------------------------------------------
@pytest.mark.spec("US-EXPLAINER-VIDEO-R055")
@pytest.mark.parametrize(("case", "word"), [(".", "Mossgate"), ("home", "Underroot"), ("play", "Underroot")])
def test_the_example_film_paints_every_shot_the_same_way_twice(
    tmp_path: Path, case: str, word: str
) -> None:
    """R055: the shipped case plays in the library; one time gives one picture."""
    sync = pytest.importorskip("playwright.sync_api")
    example = EXAMPLE / case
    for name in ("film.json", "script.json"):
        (tmp_path / name).write_bytes((example / name).read_bytes())
    film = json.loads((example / "film.json").read_text(encoding="utf-8"))
    for picture in [film["logo"], *(p["src"] for p in film.get("pictures", {}).values())]:
        (tmp_path / picture).write_bytes((example / picture).read_bytes())
    (tmp_path / "font.woff2").write_bytes(b"")
    script = json.loads((example / "script.json").read_text(encoding="utf-8"))
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "beats.json").write_text(
        json.dumps(beats_of(script["sentences"])), encoding="utf-8")
    manifest = world_film.assemble(tmp_path)
    times = [t for _, t in gates.shot_times(manifest)]
    spoken = [(s["start"] + s["end"]) / 2 + manifest["lead"]
              for s in manifest["beats"]["sentences"]]
    try:
        samples = gates._probe_part(str(tmp_path), times + spoken)
        first, _, again = gates._look_part(
            str(tmp_path), [(times[3], True, True), (times[5], True, True), (times[3], True, True)], 1.0)
    except sync.Error as exc:
        if "Executable doesn't exist" in str(exc):
            pytest.skip("no Chromium on this host")
        raise
    assert first == again
    assert all(s["caption"] for s in samples[len(times):])  # every sentence is also read
    assert any(word in x["text"] for s in samples for x in s["texts"])


@pytest.mark.spec("US-EXPLAINER-VIDEO-R061")
def test_the_contents_card_names_every_chapter_and_the_next_one(tmp_path: Path) -> None:
    """R061: the card holds all titles, leaves the chapters alone, and lifts the next one."""
    sync = pytest.importorskip("playwright.sync_api")
    film = json.loads((EXAMPLE / "home" / "film.json").read_text(encoding="utf-8"))
    film["scenes"] = ["cold", "memory", "own", "contents"]
    film["case"]["contents"] = "house"
    script = json.loads((EXAMPLE / "home" / "script.json").read_text(encoding="utf-8"))
    for sentence in script["sentences"]:
        sentence["pause"] = 3.0
    starts = ["cost", "under", "rule", "ask", "guest", "firm"]
    titles = [f"Part{k}" for k in range(6)]
    script["chapters"] = [{"id": t.lower(), "title": t, "icon": "book", "color": "leaf", "from": s}
                          for t, s in zip(titles, starts, strict=True)]
    (tmp_path / film["logo"]).write_bytes((EXAMPLE / "home" / film["logo"]).read_bytes())
    (tmp_path / "font.woff2").write_bytes(b"")
    (tmp_path / "assets").mkdir()
    beats = beats_of(script["sentences"])
    for name, data in (("film", film), ("script", script), ("assets/beats", beats)):
        (tmp_path / f"{name}.json").write_text(json.dumps(data), encoding="utf-8")
    lead = world_film.assemble(tmp_path)["lead"]
    at = {s["id"]: s for s in beats["sentences"]}
    times = [at["house"]["end"] + lead - 0.1, at["rule"]["start"] + lead + 0.5,
             *(at[s]["start"] + lead - 0.7 for s in starts[1:])]
    try:
        samples = gates._probe_part(str(tmp_path), times)
    except sync.Error as exc:
        if "Executable doesn't exist" in str(exc):
            pytest.skip("no Chromium on this host")
        raise
    size = [{x["text"]: x["px"] for x in s["texts"] if x["text"] in titles} for s in samples]
    assert set(size[0]) == set(titles)
    assert size[1] == {}  # a chapter that plays is not covered
    for k, seen in enumerate(size[2:], 1):
        assert set(seen) == set(titles)
        assert seen[titles[k]] > 1.1 * max(v for t, v in seen.items() if t != titles[k])


@pytest.mark.spec("US-EXPLAINER-VIDEO-R068")
def test_a_chapter_is_told_from_its_data(tmp_path: Path) -> None:
    """R068: a fact grows where somebody puts it, and new code is also said plainly."""
    sync = pytest.importorskip("playwright.sync_api")
    example = EXAMPLE / "play"
    film = json.loads((example / "film.json").read_text(encoding="utf-8"))
    script = json.loads((example / "script.json").read_text(encoding="utf-8"))
    (tmp_path / film["logo"]).write_bytes((example / film["logo"]).read_bytes())
    (tmp_path / "font.woff2").write_bytes(b"")
    (tmp_path / "assets").mkdir()
    beats = beats_of(script["sentences"])

    def paint(*times: float) -> list[set[str]]:
        for name, data in (("film", film), ("script", script), ("assets/beats", beats)):
            (tmp_path / f"{name}.json").write_text(json.dumps(data), encoding="utf-8")
        world_film.assemble(tmp_path)
        return [{x["text"] for x in s["texts"]}
                for s in gates._probe_part(str(tmp_path), list(times))]

    put = film["case"]["play"]["items"][0]["put"]
    line = film["case"]["play"]["boards"][0]["lines"][0]
    try:
        lead = film["lead"]
        first = world_film.cue_time(beats, put, lead)
        code = world_film.cue_time(beats, line["at"], lead)
        card, before, after, new, still, later = paint(
            0.1, first - 0.6, first + 1.5, code + 0.6, code + 2.0, code + 4.5)
    except sync.Error as exc:
        if "Executable doesn't exist" in str(exc):
            pytest.skip("no Chromium on this host")
        raise
    assert {c["title"] for c in script["chapters"]} <= card
    assert "Book" not in before and "Book" in after
    assert {line["code"], line["plain"]} <= new and line["plain"] in still
    assert line["code"] in later and line["plain"] not in later
    film["case"]["play"]["items"][0]["put"] = "book:nobody+0.5"
    with pytest.raises(sync.Error, match="CUE_UNBOUND|nobody"):
        paint(0.1)


# -- connector films from a list -------------------------------------------------
CASE = EXAMPLE / "connector" / "case.json"


def connector_repos(folder: Path) -> dict[str, Path]:
    """Two small repositories that declare what the shipped case needs."""
    case, roots = json.loads(CASE.read_text(encoding="utf-8")), {}
    for name in (case["connector"], case["with"]):
        repo = roots[name] = folder / name
        (repo / "pkg").mkdir(parents=True)
        (repo / "specs" / "content").mkdir(parents=True)
        (repo / "README.md").write_text(f"Set {case['keys'][name]}.\n", encoding="utf-8")
        # The last line would fail if the file were ever run.
        (repo / "pkg" / "connector_sources.py").write_text(
            f"SOURCES = (source_meta(\n    source_id=\"{name.partition('-')[0]}-library{'-items' if name < 'b' else ''}\",\n"
            "    record_type=\"Book\",\n    fields={\"kind\": \"Type\", \"duration\": \"media.duration\"},\n    edges=[{\n"
            f"        \"contract\": \"{case['contract']}\",\n        \"role\": \"peer\",\n"
            "    }, *_more_edges()],\n),)\n"
            "raise RuntimeError\n", encoding="utf-8")
        (repo / "specs" / "content" / "spec.md").write_text(
            f"## Cross-connector use cases\n\n### {case['question']} Which audiobooks and books does Jellyfin hold?\n",
            encoding="utf-8")
    return roots


def load_table(folder: Path, **loaded: str) -> Path:
    """Results of a load, as ``connector="<loaded> of <declared>"``."""
    path, rows = folder / "loads.json", []
    for name, text in loaded.items():
        done, wanted = (int(part) for part in (text or "0 of 0").split(" of "))
        rows += [[f"{name.replace('_', '-')}/source-{i}",
                  "loads" if i < done else ("fault", "waits_for_setting")[i % 2], "made up"]
                 for i in range(wanted)]
    path.write_text(json.dumps({"columns": ["source", "result", "detail"], "rows": rows}),
                    encoding="utf-8")
    return path


@pytest.mark.spec("US-EXPLAINER-VIDEO-R064")
def test_a_connector_film_needs_its_sources_loaded(tmp_path: Path) -> None:
    """R064: proven sources give a checked project; anything less gives its reason."""
    roots, out = connector_repos(tmp_path), tmp_path / "out"
    good = load_table(tmp_path, audiobookshelf_mcp="2 of 2", jellyfin_mcp="1 of 1")
    film_series.write(CASE, roots, good, out)
    assert film_brief.findings(out, roots) == []
    release = json.loads((out / "brief.json").read_text(encoding="utf-8"))["release"]
    assert not release["public"] and "read, key, join, answer" in release["until"]

    def refusal(change: dict | None = None, loads: Path = good) -> str:
        data = json.loads(CASE.read_text(encoding="utf-8")) | (change or {})
        file = tmp_path / "bad.json"
        file.write_text(json.dumps(data), encoding="utf-8")
        with pytest.raises(film_series.SeriesError) as caught:
            film_series.write(file, roots, loads, tmp_path / "refused")
        return str(caught.value)

    tests = roots["jellyfin-mcp"] / "tests"
    tests.mkdir()
    (tests / "test_x.py").write_text("def test_it_joins():\n    pass\n", encoding="utf-8")
    proof = dict.fromkeys(film_series.CLAIMS, "tests/test_x.py::test_it_joins")
    public = tmp_path / "public.json"
    public.write_text(json.dumps(json.loads(CASE.read_text(encoding="utf-8")) | {"proof": proof}),
                      encoding="utf-8")
    film_series.write(public, roots, good, out)
    assert film_brief.findings(out, roots) == []  # every claim of a public film has its test
    assert "NO_PROOF" in refusal({"proof": proof | {"key": "tests/test_x.py::test_gone"}})
    assert "NO_JOIN_KEY" in refusal({"contract": "other"})
    assert "NO_QUESTION" in refusal({"question": "CQ-9"})
    assert "CASE_INCOMPLETE" in refusal({"item": None})
    assert "CUE_UNBOUND" in refusal({"cues": {"found": "unsaid"}})
    whale = {"name": "The Paper Whale", "mark": "2019", "icon": "whale", "color": "violet"}
    drawn = refusal({"item": whale})  # the library would draw a sprout in its place
    assert "NOT_DRAWN" in drawn and "headphones" in drawn
    assert "NOT_DRAWN" in refusal({"furniture": ["boiler"]})  # a thing without a part in the story
    assert "NOT_DRAWN" in refusal({"ending": "waves"})
    assert "NOT_DRAWN" in refusal({"room": "cellar"})
    assert "CASE_INCOMPLETE" in refusal({"keys": {"audiobookshelf-mcp": "AUDIOBOOKSHELF_TOKEN"}})
    assert "armchair, table" in refusal({"ending": "listen"})
    assert {"violet", "mango"} <= set(film_series.drawings()["color"])
    assert {"long", "crop"} <= set(film_series.drawings()["hair"])
    for short in ({"audiobookshelf_mcp": "1 of 2", "jellyfin_mcp": "1 of 1"},
                  {"audiobookshelf_mcp": "2 of 2", "jellyfin_mcp": ""},
                  {"audiobookshelf_mcp": "2 of 2"}, {"audiobookshelf_mcp": "0 of 0"}):
        assert "NOT_LOADED" in refusal(loads=load_table(tmp_path, **short))
    other = tmp_path / "other.json"
    other.write_text('{"rows": [["jellyfin-mcp/library", "loads"]]}', encoding="utf-8")
    assert "LOADS_UNREADABLE" in refusal(loads=other)
    assert not (tmp_path / "refused").exists()


@pytest.mark.spec("US-EXPLAINER-VIDEO-R066")
def test_a_short_story_becomes_a_whole_case(tmp_path: Path) -> None:
    """R066: a story is filled from the repositories; a pair that cannot meet gets no case."""
    roots, shown = connector_repos(tmp_path), EXAMPLE / "connector"
    file, = film_series.fill_all(shown / "stories.json", shown / "places.json", roots, tmp_path / "cases")
    out = tmp_path / "out"
    case = film_series.write(file, roots, tmp_path, out, draft=True)
    assert film_brief.findings(out, roots) == []
    assert case["with"] == "jellyfin-mcp" and set(case["keys"]) == set(roots)
    assert " ".join(case["bubble"]) == case["asks"] and len(case["bubble"]) == 2
    assert case["systems"][0]["house"] != case["systems"][1]["house"]

    story = json.loads((shown / "stories.json").read_text(encoding="utf-8"))["stories"][0]
    places = json.loads((shown / "places.json").read_text(encoding="utf-8"))["places"]

    def refusal(rows: list[dict], known: dict = places) -> str:
        for name, data in (("stories", rows), ("places", known)):
            (tmp_path / f"{name}.json").write_text(json.dumps({name: data}), encoding="utf-8")
        with pytest.raises(film_series.SeriesError) as caught:
            film_series.fill_all(tmp_path / "stories.json", tmp_path / "places.json", roots, tmp_path / "no")
        return str(caught.value)

    def partner(**change: object) -> dict:
        return places | {"jellyfin-mcp": places["jellyfin-mcp"] | change}

    assert "ALIKE: title" in refusal([story, story])
    assert "STORY_INCOMPLETE: answer" in refusal([story | {"answer": ""}])
    assert "CUE_UNBOUND" in refusal([story | {"acts": "sings"}])
    assert "CUE_UNBOUND" in refusal([story | {"differs": "twice"}])
    assert "NOT_DRAWN: no sky 'hail'" in refusal([story | {"stage": {"sky": "hail"}}])
    # one contract, but a game never has the key of a book
    assert "NO_PARTNER" in refusal([story], partner(forms={"media-library-link": ["game"]}))
    assert "NO_PARTNER" in refusal([story], partner(key=None))  # the film shows the partner's key
    assert "NO_QUESTION" in refusal([story], partner(name="Another Shelf"))
    assert case["item"]["icon"] == story["shows"][0]["icon"]  # the card in the room is the record itself
    # a place that anybody may read gets no key, neither in the words nor in the picture
    free = film_series.fill(story, places | {"audiobookshelf-mcp": places["audiobookshelf-mcp"] | {"key": None}}, roots)
    film_series.check_case(free)
    assert "Jellyfin opens only with its own key." in json.dumps(film_series.script_of(free))
    assert [s["open"] for s in film_series.film_of(free)["case"]["systems"]] == [True, False]
    assert film_series.room_for("The order desk!", 84) > film_series.room_for("It is still it!", 84)
    for repo in roots.values():  # two references have no anchor between them
        source = repo / "pkg" / "connector_sources.py"
        source.write_text(source.read_text(encoding="utf-8").replace("peer", "reference"), encoding="utf-8")
    assert "NO_PARTNER" in refusal([story])
    assert not (tmp_path / "no").exists()
    assert len({json.dumps(film_series.look_of(n)) for n in range(60)}) == 60
    # two neighbours in a series never share side, place of the card or weather
    sets = [film_series.stage_of(n, film_series.drawings()["view"]) for n in range(60)]
    assert all(a[k] != b[k] for a, b in zip(sets, sets[1:], strict=False) for k in ("mirror", "place", "sky"))
    assert len({json.dumps(s) for s in sets[:24]}) >= 20


@pytest.mark.spec("US-EXPLAINER-VIDEO-R067")
def test_a_connector_film_shows_the_real_use_of_its_service(tmp_path: Path) -> None:
    """R067: question, answer, thing and pages come from one declared use case, or there is no film."""
    roots, shown = connector_repos(tmp_path), EXAMPLE / "connector"
    places = json.loads((shown / "places.json").read_text(encoding="utf-8"))["places"]
    story = json.loads((shown / "stories.json").read_text(encoding="utf-8"))["stories"][0]

    def told(**change: object) -> None:
        film_series.check_use(film_series.fill(story | change, places, roots), roots)

    def page(**change: str) -> list[dict]:
        return [story["shows"][0] | change, story["shows"][1]]

    told()
    for change, why in (
            ({"asks": "Can Grandma come for tea?"}, "the question"),
            ({"answer": "Yes: she is on her way."}, "the answer"),
            ({"thing": "garden"}, "the thing"),
            ({"item": story["item"] | {"icon": "ship"}}, "the card in the room"),
            ({"shows": page(record="Teapot")}, "is no record of"),
            ({"shows": page(field="warmth")}, "has no field 'warmth'"),
            ({"shows": page(source="teapots")}, "declares no source"),
            ({"shows": page(source="tool:pour_tea")}, "has no tool")):
        with pytest.raises(film_series.SeriesError, match="NO_USE_CASE") as caught:
            told(**change)
        assert why in str(caught.value)
    # An answer that the card or the first sentence already shows is no answer; a plain yes gives nothing away.
    whale = story | {"item": story["item"] | {"name": "Glass Whale"}, "reply": "The whale!",
                     "answer": "The whale: both libraries hold the audiobook."}
    with pytest.raises(film_series.SeriesError, match="known before the question: whale"):
        told(**whale)
    told(**whale | {"reply": "Yes, it is!", "answer": "Yes: both libraries hold the audiobook."})
    (roots["audiobookshelf-mcp"] / "pkg" / "tools.py").write_text(
        'def list_audiobooks():\n    return {"narrator": ""}\n', encoding="utf-8")
    told(shows=page(source="tool:list_audiobooks", field="narrator"))  # what a tool answers counts as well
    spec = roots["audiobookshelf-mcp"] / "specs" / "content" / "spec.md"
    spec.write_text(spec.read_text(encoding="utf-8").replace("and books does Jellyfin", "does a photo album"), encoding="utf-8")
    with pytest.raises(film_series.SeriesError, match="names neither jellyfin-mcp"):
        told(question=["audiobookshelf-mcp", "CQ-1"], shows=[story["shows"][0], story["shows"][1]])


@pytest.mark.spec("US-EXPLAINER-VIDEO-R064")
def test_the_series_stops_at_the_first_failed_step_and_keeps_its_price(tmp_path: Path) -> None:
    """R064: steps run in order, a failure ends the series, and a film has a price."""
    roots = connector_repos(tmp_path)
    load_table(tmp_path, audiobookshelf_mcp="2 of 2", jellyfin_mcp="1 of 1")
    listing = tmp_path / "series.json"
    listing.write_text(json.dumps({
        "films": [str(CASE), str(CASE)], "roots": {n: str(p) for n, p in roots.items()},
        "loads": "loads.json", "out": "films"}), encoding="utf-8")
    calls: list[str] = []

    def runner(fails: str):
        def execute(command: list[str], check: bool):
            calls.append(Path(command[1]).name)
            return SimpleNamespace(returncode=int(calls[-1] == fails))
        return execute

    with pytest.raises(film_series.SeriesError, match="STEP_FAILED: .*gates"):
        film_series.run(listing, runner("film_gates.py"))
    assert calls == ["narrate.py", "film_brief.py", "film_gates.py"]  # no render, no second film
    project = tmp_path / "films" / "audiobookshelf-mcp"
    film_series.price(project, "viewers", seconds=4.0, tokens=900)
    book = json.loads((project / "price.json").read_text(encoding="utf-8"))
    assert [s["step"] for s in book["steps"]] == ["write", "voice", "brief", "gates", "viewers"]
    assert book["tokens"] == 900 and book["seconds"] >= 4.0
    calls.clear()
    assert len(film_series.run(listing, runner("none"))) == 2
    assert calls[3:6] == ["world_film.py", "cold_viewer.py", "film_release.py"]
    calls.clear()
    with pytest.raises(film_series.SeriesError, match="STEP_FAILED: .*voice"):
        film_series.board(project, [], 2, runner("narrate.py"))  # a storyboard renders no film
    film_series.board(project, [], 2, runner("none"))
    assert calls == ["narrate.py", "narrate.py", "world_film.py"]


ONE_SIGN = {"ending": "cheer", "room": "moss", "furniture": ["desk", "rack", "clock", "board"],
            "item": {"name": "Old Oak", "mark": "oak.example", "icon": "headphones", "color": "sky", "signs": 1}}


MIRRORED = {"stage": {"mirror": True, "place": "easel", "view": "door", "sky": "rain", "hang": "up"},
            "reply": ["An address at home!"], "answerWidth": 905}


@pytest.mark.spec("US-EXPLAINER-VIDEO-R064")
@pytest.mark.parametrize("change", [{}, ONE_SIGN, MIRRORED], ids=["two-signs", "one-sign", "mirrored"])
def test_a_connector_case_plays_from_question_to_answer(change: dict, tmp_path: Path) -> None:
    """R064: the shipped case shows question, both systems, the shared item and the answer."""
    sync = pytest.importorskip("playwright.sync_api")
    out, file = tmp_path / "out", tmp_path / "case.json"
    file.write_text(json.dumps(json.loads(CASE.read_text(encoding="utf-8")) | change), encoding="utf-8")
    case = film_series.write(file, connector_repos(tmp_path), tmp_path, out, draft=True)
    Image.new("RGB", (64, 64), "green").save(out / "logo.png")
    (out / "font.woff2").write_bytes(b"")
    script = json.loads((out / "script.json").read_text(encoding="utf-8"))
    beats = beats_of(script["sentences"])
    (out / "assets" / "beats.json").write_text(json.dumps(beats), encoding="utf-8")
    lead = world_film.assemble(out)["lead"]
    at = {s["id"]: s for s in beats["sentences"]}
    wanted = {"ask": case["bubble"], "where": ["?"], "visit": [s["name"] for s in case["systems"]],
              "same": [case["item"]["mark"]], "answer": case["reply"]}
    try:
        samples = gates._probe_part(
            str(out), [at[k]["end"] + lead for k in wanted]
            + [at[k]["start"] + lead + 0.1 for k in ("ask", "answer")] + [at["join"]["end"] + lead])
    except sync.Error as exc:
        if "Executable doesn't exist" in str(exc):
            pytest.skip("no Chromium on this host")
        raise
    both = [x["text"] for x in samples.pop()["texts"]]  # the pages meet, and neither loses its words
    # a name is on both pages only where the key really rests on it
    assert [both.count(case["item"][k]) for k in ("name", "mark")] == [0 if "item" in change else 2, 2], both
    # the whole home is turned: the card hangs on the other side of the lamp
    card = next(x["box"] for x in samples[0]["texts"] if x["text"] == case["wish"])
    assert (card[0] > 960) is not ("stage" in change)
    assert all(s["tight"] == [] for s in samples)
    told = next(x["box"] for x in samples[4]["texts"] if x["text"] == case["reply"][0])
    assert told[0] > 0 and told[2] < 1920  # a long answer stays inside the picture
    solved, open_ = ({x["text"] for x in samples.pop()["texts"]} for _ in range(2))
    assert case["wish"] in open_ and case["wish"] not in solved  # no trouble is left in the answer
    for (name, words), sample in zip(wanted.items(), samples, strict=True):
        seen = {x["text"] for x in sample["texts"]}
        assert set(words) <= seen, (name, seen)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R064")
@pytest.mark.parametrize("change, rest", [  # rest: seconds more before the close
    ({"ending": "take"}, 0.0),
    ({"ending": "sit", "furniture": ["armchair", "lamp", "shelf", "picture"]}, 4.5)], ids=["take", "sit"])
def test_the_person_keeps_moving_until_the_film_ends(change: dict, rest: float, tmp_path: Path) -> None:
    """R064: also with a long last sentence nobody holds one pose through the answer and the close."""
    sync = pytest.importorskip("playwright.sync_api")
    out, file = tmp_path / "out", tmp_path / "case.json"
    file.write_text(json.dumps(json.loads(CASE.read_text(encoding="utf-8")) | change), encoding="utf-8")
    film_series.write(file, connector_repos(tmp_path), tmp_path, out, draft=True)
    Image.new("RGB", (64, 64), "green").save(out / "logo.png")
    (out / "font.woff2").write_bytes(b"")
    beats = beats_of(json.loads((out / "script.json").read_text(encoding="utf-8"))["sentences"])
    at = {s["id"]: s for s in beats["sentences"]}
    late = at["answer"]["end"] + 7.5 - at["after"]["words"][-1]["start"]
    for sentence, by in ((at["after"], late), (at["close"], late + rest)):  # the last words come late
        for part in (sentence, *sentence["words"]):
            part["start"], part["end"] = part["start"] + by, part["end"] + by
    beats["duration"] += late + rest
    (out / "assets" / "beats.json").write_text(json.dumps(beats), encoding="utf-8")
    lead = world_film.assemble(out)["lead"]
    begin, end = at["answer"]["start"] + lead, at["close"]["end"] + lead + 4
    try:
        samples = gates._probe_part(str(out), [begin + i / 2 for i in range(int((end - begin) * 2))])
    except sync.Error as exc:
        if "Executable doesn't exist" in str(exc):
            pytest.skip("no Chromium on this host")
        raise
    assert gates.pose_findings(samples) == []


@pytest.mark.spec("US-EXPLAINER-VIDEO-R067")
def test_bad_news_gets_no_smile(tmp_path: Path) -> None:
    """R067: the person is glad about an answer, and worried when the case calls it grave."""
    sync = pytest.importorskip("playwright.sync_api")
    moods = {}
    for grave in (False, True):
        out, file = tmp_path / f"out{grave}", tmp_path / "case.json"
        case = json.loads(CASE.read_text(encoding="utf-8")) | {"ending": "call", "grave": grave}
        file.write_text(json.dumps(case), encoding="utf-8")
        film_series.write(file, connector_repos(tmp_path / str(grave)), tmp_path, out, draft=True)
        Image.new("RGB", (64, 64), "green").save(out / "logo.png")
        (out / "font.woff2").write_bytes(b"")
        beats = beats_of(json.loads((out / "script.json").read_text(encoding="utf-8"))["sentences"])
        (out / "assets" / "beats.json").write_text(json.dumps(beats), encoding="utf-8")
        lead = world_film.assemble(out)["lead"]
        end = next(s["end"] for s in beats["sentences"] if s["id"] == "answer")
        try:
            rigs = gates._probe_part(str(out), [end + lead])[0]["rigs"]
        except sync.Error as exc:
            if "Executable doesn't exist" in str(exc):
                pytest.skip("no Chromium on this host")
            raise
        moods[grave] = rigs[0][1][8]  # the mood in the pose of a rig
    assert moods[True] < 0 < moods[False]


@pytest.mark.spec("US-EXPLAINER-VIDEO-R065")
def test_a_release_has_a_safe_tag_a_text_version_and_a_small_file() -> None:
    """R065: no tag starts a package release, every sentence is readable, one web file is small."""
    film_release.check_tag("film-1.0.0")
    for tag in ("video-1.0.0", "v1.0.0", "film-1"):
        with pytest.raises(film_release.ReleaseError, match="FILM_TAG_UNSOUND"):
            film_release.check_tag(tag)
    beats = beats_of(spoken(("a", "x", "A pot is gone."), ("b", "x", " ".join(["word"] * 24))))
    text = {"title": "T", "summary": "S", "scenes": [{"title": "One", "seen": "A shop.", "to": "b"}]}
    told = film_release.text_version(text, beats["sentences"])
    assert told[0]["said"].startswith("A pot is gone. word")
    for to in ("a", "nowhere"):
        short = {**text, "scenes": [{**text["scenes"][0], "to": to}]}
        with pytest.raises(film_release.ReleaseError, match="TEXT_INCOMPLETE"):
            film_release.text_version(short, beats["sentences"])
    blocks = film_release.captions(beats, 1.0).strip().split("\n\n")
    assert blocks[0] == "WEBVTT" and blocks[1].startswith("00:01.000 --> 00:03.000")
    assert all(len(b.split("\n")) <= 3 for b in blocks)  # the time and two lines
    assert " ".join(" ".join(b.split("\n")[1:]) for b in blocks[1:]) == told[0]["said"]
    for seconds in (60, 75):
        size = (film_release.small_rate(seconds) + film_release.SOUND) * seconds / 8
        assert size < film_release.SMALL_BYTES


@pytest.mark.spec("US-EXPLAINER-VIDEO-R065")
def test_a_passed_film_is_packed_with_its_digests(tmp_path: Path) -> None:
    """R065: the record names every file as it is; a film that changed is refused."""
    try:
        encoder = world_film.render_video.require_ffmpeg()
    except world_film.render_video.RenderError:
        pytest.skip("no FFmpeg on this host")
    (tmp_path / "assets").mkdir()
    beats = beats_of(spoken(("a", "x", "A pot is gone.")))
    files = {"script": {"format": "connector"}, "film": {"lead": 0.5}, "manifest": {},
             "assets/beats": beats, "text": {"title": "T", "summary": "S", "scenes": [
                 {"title": "One", "seen": "A shop.", "to": "a"}]}}
    for name, data in files.items():
        (tmp_path / f"{name}.json").write_text(json.dumps(data), encoding="utf-8")
    (tmp_path / "scene.html").write_text("<svg></svg>", encoding="utf-8")
    film = tmp_path / "film.mp4"
    subprocess.run([encoder, "-v", "error", "-f", "lavfi", "-i", "testsrc=s=320x180:d=5", "-f",
                    "lavfi", "-i", "sine=d=5", "-shortest", str(film)], check=True)
    (tmp_path / "gates.json").write_text(
        json.dumps({"passed": True, "digest": gates.film_digest(tmp_path)}), encoding="utf-8")
    record = film_release.pack(tmp_path, film, tmp_path / "out", "film-1.0.0", 1)
    made = {p.name for p in (tmp_path / "out").iterdir() if p.is_file()}
    assert made == set(record["files"]) | {"player.json"} and len(made) == 8
    for name, entry in record["files"].items():
        data = (tmp_path / "out" / name).read_bytes()
        assert entry == {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
    kept = json.loads((tmp_path / "out" / "repository" / "scene.json").read_text(encoding="utf-8"))
    assert kept == files["film"]
    assert record["served"] == ["final-720.mp4"]  # the full size stays in the release
    (tmp_path / "manifest.json").write_text('{"title": "other"}', encoding="utf-8")
    with pytest.raises(world_film.FilmError, match="GATES_OUTDATED"):
        film_release.pack(tmp_path, film, tmp_path / "out", "film-1.0.0", 1)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R062")
def test_the_skill_teaches_the_recipe_by_its_gates_and_example() -> None:
    """R062: the steps run the real tools, and the example keeps the script rules."""
    spec = yaml.safe_load((SKILL / "skill.spec.yml").read_text(encoding="utf-8"))
    steps = " ".join(s["command"] for s in spec["steps"])
    for tool in ("film_brief.py", "narrate.py", "world_film.py stills", "film_gates.py",
                 "world_film.py film", "cold_viewer.py pack", "cold_viewer.py check",
                 "film_release.py"):
        assert tool in steps
    recipe = (SKILL / "references" / "film-recipe.md").read_text(encoding="utf-8")
    for name in film_brief.FORMATS:
        assert f"**{name}**" in recipe
    assert "film-<version>" in recipe and "FILM_TAG_STARTS_WORKFLOW" in recipe
    for example in (EXAMPLE, EXAMPLE / "home"):
        brief = json.loads((example / "brief.json").read_text(encoding="utf-8"))
        script = json.loads((example / "script.json").read_text(encoding="utf-8"))
        assert film_brief.brief_findings(brief, {"product": EXAMPLE / "product"}) == []
        assert film_brief.sentence_findings(script["sentences"]) == []
        assert film_brief.term_findings(brief, script["sentences"], {}) == []
        assert film_brief.count_findings(brief, script["sentences"]) == []
        assert film_brief.word_findings(brief, script["sentences"]) == []
        assert brief["release"]["public"]  # the whole rule: every claim names its test
        assert film_brief.proof_findings(brief, script["sentences"]) == []
        text = json.loads((example / "text.json").read_text(encoding="utf-8"))
        film_release.text_version(text, script["sentences"])  # the scenes tell every sentence
