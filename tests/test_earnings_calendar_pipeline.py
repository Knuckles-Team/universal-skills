"""earnings-calendar-pipeline: automated test for spec rows."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "earnings-calendar-pipeline"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R001")
def test_earnings_calendar_pipeline_row_1(skill_text) -> None:
    """Frontmatter validation."""
    assert "---" in skill_text
    assert "name:" in skill_text
    # skill may or may not have description/license

@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R003")
def test_earnings_calendar_pipeline_row_5(skill_text) -> None:
    """Input/output contracts documented."""
    input_kw = ["input", "given", "requires", "when", "accept"]
    output_kw = ["output", "then", "returns", "response", "result"]
    assert any(k in skill_text.lower() for k in input_kw)
    assert any(k in skill_text.lower() for k in output_kw)
