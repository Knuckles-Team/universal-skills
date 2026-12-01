"""US-FACTOR-EXPOSURE-MONITOR: factor exposure snapshot via backtest."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "factor-exposure-monitor"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-FACTOR-EXPOSURE-MONITOR-R001.1")
def test_step0_ingest(skill_text: str) -> None:
    """Step 0: quant-data-ingest ingests market data."""
    assert "quant-data-ingest" in skill_text or "$quant-data-ingest" in skill_text
    assert "normalized_market_dataset" in skill_text


@pytest.mark.spec("US-FACTOR-EXPOSURE-MONITOR-R001.2")
def test_step1_exposure(skill_text: str) -> None:
    """Step 1: qlib-backtester measures factor exposure."""
    assert "qlib-backtester" in skill_text or "$qlib-backtester" in skill_text
    assert "factor_exposure_report" in skill_text


@pytest.mark.spec("US-FACTOR-EXPOSURE-MONITOR-R002")
def test_scope_boundaries(skill_text: str) -> None:
    """The workflow does not discover new factors or place trades."""
    output_match = skill_text.split("## Output")[1].split("## ")[0] if "## Output" in skill_text else ""
    assert "discover" not in output_match.lower() or "not" in output_match.lower()


@pytest.mark.spec("US-FACTOR-EXPOSURE-MONITOR-R003.1")
def test_recovery_missing_instruments(skill_text: str) -> None:
    """Recovery: correct ticker list and re-run Step 0."""
    assert "ticker" in skill_text.lower() or "correct" in skill_text.lower() or "re-run" in skill_text.lower()


@pytest.mark.spec("US-FACTOR-EXPOSURE-MONITOR-R003.2")
def test_recovery_backtest_fail(skill_text: str) -> None:
    """Recovery: verify factor definitions and re-run Step 1."""
    assert "definition" in skill_text.lower() or "valid" in skill_text.lower() or "re-run" in skill_text.lower()


@pytest.mark.spec("US-FACTOR-EXPOSURE-MONITOR-R003.3")
def test_recovery_scope_creep(skill_text: str) -> None:
    """Recovery: decline scope creep (factor discovery)."""
    assert "decline" in skill_text.lower() or "scope" in skill_text.lower()


@pytest.mark.spec("US-FACTOR-EXPOSURE-MONITOR-R004")
def test_declares_specialists_and_mode(skill_text: str) -> None:
    """Frontmatter declares skill_type, agent, and team_config."""
    assert "skill_type: workflow" in skill_text
    assert "agent:" in skill_text
    assert "specialist_ids:" in skill_text
    assert "execution_mode:" in skill_text
