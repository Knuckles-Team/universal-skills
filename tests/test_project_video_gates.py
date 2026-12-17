"""explainer-video: the project-video gates refuse what a viewer would reject.

Pure functions over small fixtures; no browser, voice engine or network.
"""

# spec: US-EXPLAINER-VIDEO-R032
# spec: US-EXPLAINER-VIDEO-R033
# spec: US-EXPLAINER-VIDEO-R034

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "universal_skills" / "skills" / "explainer-video" / "scripts"


def _load(name: str):
    sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


gates = _load("video_gates")
driver = _load("repo_video")

FACTS = {"numbers": {21}, "tools": {"demo_get_tide"}, "urls": ["https://github.com/Knuckles-Team/"], "numbers_float": [37.8063]}


def _story(*texts: str, screen: list[str] | None = None) -> dict:
    return {"sentences": [{"text": t} for t in texts], "screen": screen or [], "glossed": []}


def _checks(findings: list[dict]) -> set[str]:
    return {f["check"] for f in findings}


def test_a_retired_name_is_refused_in_narration_and_on_screen() -> None:
    found = gates.text_gates(_story("Built on the agent-connector-sdk.", screen=["geniusbot"]), FACTS)
    assert [f["where"] for f in found if f["check"] == "RETIRED_NAME"] == ["narration", "screen"]


def test_jargon_is_refused_unless_glossed() -> None:
    assert "JARGON" in _checks(gates.text_gates(_story("It speaks SPARQL and Cypher."), FACTS))
    story = _story("It speaks SPARQL.")
    story["glossed"] = ["sparql"]
    assert "JARGON" not in _checks(gates.text_gates(story, FACTS))


def test_a_long_sentence_is_refused() -> None:
    text = " ".join(["word"] * 25) + "."
    assert "READING_LEVEL" in _checks(gates.text_gates(_story(text), FACTS))


def test_a_number_the_repository_does_not_support_is_refused() -> None:
    assert "UNGROUNDED" in _checks(gates.text_gates(_story("It has 22 tools."), FACTS))
    assert "UNGROUNDED" not in _checks(gates.text_gates(_story("It has 21 tools."), FACTS))
    assert "UNGROUNDED" in _checks(gates.text_gates(_story("It has twenty-two tools."), FACTS))


def test_a_tool_name_the_connector_does_not_serve_is_refused() -> None:
    found = gates.text_gates(_story("Call demo_get_tide.", screen=["demo_get_moon_phase"]), FACTS)
    assert [f["evidence"] for f in found if f["check"] == "UNGROUNDED"] == ["tool demo_get_moon_phase not served by the connector"]


def test_a_placeholder_that_is_not_a_repository_fact_is_refused() -> None:
    with pytest.raises(driver.BuildError, match="UNKNOWN_PLACEHOLDER"):
        driver.expand("It has {made_up} tools.", {"tool_count": "21"})


def _box(**kw) -> dict:
    base = {"id": "b", "x": 100, "y": 200, "w": 300, "h": 200, "op": 1.0, "text": "box", "sw": 300, "cw": 300, "sh": 200, "ch": 200, "cap": False, "box": True, "img": False}
    base.update(kw)
    return base


def test_a_box_outside_the_safe_frame_is_clipped() -> None:
    assert "CLIPPED" in _checks(gates.probe_gates(1.0, [_box(x=1700, w=300)]))


def test_overflowing_content_is_clipped() -> None:
    assert "CLIPPED" in _checks(gates.probe_gates(1.0, [_box(sw=420, cw=300)]))


def test_two_partly_overlapping_boxes_are_refused_but_nesting_is_fine() -> None:
    assert "OVERLAP" in _checks(gates.probe_gates(1.0, [_box(), _box(x=250, y=250, text="other")]))
    assert "OVERLAP" not in _checks(gates.probe_gates(1.0, [_box(), _box(x=120, y=220, w=100, h=50, text="inner")]))


def test_content_running_into_the_caption_is_refused() -> None:
    caption = _box(id="caption", x=64, y=892, w=1792, h=148, cap=True, box=False, text="A caption")
    assert "OVERLAP" in _checks(gates.probe_gates(1.0, [_box(y=800, h=150), caption]))


def test_text_at_partial_opacity_at_rest_is_refused_and_a_transition_is_allowed() -> None:
    assert "HALF_FADED" in _checks(gates.probe_gates(1.0, [_box(op=0.5)], settled=True))
    assert "HALF_FADED" not in _checks(gates.probe_gates(1.0, [_box(op=0.5)], settled=False))


def test_an_empty_frame_is_measured_from_the_pixels() -> None:
    np = pytest.importorskip("numpy")
    bg = (233, 237, 229)
    empty = np.full((1080, 1920, 3), bg, dtype="uint8")
    ink, hole = gates.occupancy(empty, bg, (64, 128, 1856, 868))
    assert ink == 0.0 and hole > 0.9
    flat_card = empty.copy()
    flat_card[200:800, 100:1800] = (22, 33, 27)
    _, hole2 = gates.occupancy(flat_card, bg, (64, 128, 1856, 868))
    assert hole2 > 0.3  # a flat filled card with nothing in it is still an empty hole
    busy = flat_card.copy()
    rng = np.random.default_rng(1)
    busy[200:800, 100:1800] = rng.integers(0, 255, (600, 1700, 3), dtype="uint8")
    ink3, hole3 = gates.occupancy(busy, bg, (64, 128, 1856, 868))
    assert ink3 > 0.5 and hole3 < 0.3


def test_the_scene_page_is_one_template_with_the_probe_contract() -> None:
    page = (SCRIPTS.parent / "references" / "templates" / "story_scene.html").read_text(encoding="utf-8")
    for needle in ("window.renderAtTime", "window.__probe", "window.__ASSETS_READY", 'id="caption"'):
        assert needle in page
    assert "fetch(" not in page  # no remote reads: the page paints from its embedded storyboard
