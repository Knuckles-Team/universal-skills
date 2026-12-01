"""US-EARNINGS-CALENDAR-PIPELINE: earnings date discovery and ingestion."""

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


@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R001.1")
def test_step0_web_search(skill_text: str) -> None:
    """Step 0: web-search locates earnings dates."""
    assert "web-search" in skill_text or "$web-search" in skill_text
    assert "earnings_date_source_packet" in skill_text


@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R001.2")
def test_step1_ingest(skill_text: str) -> None:
    """Step 1: quant-data-ingest normalizes dates."""
    assert "quant-data-ingest" in skill_text or "$quant-data-ingest" in skill_text
    assert "normalized_earnings_calendar" in skill_text


@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R002")
def test_scope_boundaries(skill_text: str) -> None:
    """The workflow does not forecast surprises or trade."""
    output_match = skill_text.split("## Output")[1].split("## ")[0] if "## Output" in skill_text else ""
    assert "forecast" not in output_match.lower() or "not" in output_match.lower()


@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R003.1")
def test_recovery_no_date(skill_text: str) -> None:
    """Recovery: widen lookahead or search investor-relations page."""
    assert "widen" in skill_text.lower() or "lookahead" in skill_text.lower() or "investor" in skill_text.lower()


@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R003.2")
def test_recovery_mixed_dates(skill_text: str) -> None:
    """Recovery: normalize to ISO 8601 and re-invoke."""
    assert "iso" in skill_text.lower() or "8601" in skill_text or "normalize" in skill_text.lower()


@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R003.3")
def test_recovery_scope_creep(skill_text: str) -> None:
    """Recovery: decline scope creep (forecasting)."""
    assert "decline" in skill_text.lower() or "scope" in skill_text.lower()


@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R004")
def test_declares_specialists_and_mode(skill_text: str) -> None:
    """Frontmatter declares skill_type, agent, and team_config."""
    assert "skill_type: workflow" in skill_text
    assert "agent:" in skill_text
    assert "specialist_ids:" in skill_text
    assert "execution_mode:" in skill_text
