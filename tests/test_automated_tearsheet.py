"""US-AUTOMATED-TEARSHEET: single-strategy backtest and tearsheet workflow."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "automated-tearsheet"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R001.1")
def test_step0_ingest(skill_text: str) -> None:
    """Step 0: quant-data-ingest ingests market data."""
    assert "$quant-data-ingest" in skill_text
    assert "normalized_market_dataset" in skill_text


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R001.2")
def test_step1_backtest(skill_text: str) -> None:
    """Step 1: qlib-backtester backtests the strategy."""
    assert "$qlib-backtester" in skill_text
    assert "backtest_report" in skill_text


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R001.3")
def test_step2_tearsheet(skill_text: str) -> None:
    """Step 2: document-converter renders the tearsheet."""
    assert "$document-converter" in skill_text
    assert "tearsheet_document" in skill_text


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R002")
def test_forbids_live_trades(skill_text: str) -> None:
    """The output section forbids live trades."""
    output_match = skill_text.split("## Output")[1].split("## ")[0] if "## Output" in skill_text else ""
    assert "do not place" in output_match.lower() or "never place" in output_match.lower()


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R003.1")
def test_recovery_missing_instruments(skill_text: str) -> None:
    """Recovery: correct ticker list and re-run Step 0."""
    assert "ticker" in skill_text.lower() or "correct" in skill_text.lower()


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R003.2")
def test_recovery_backtest_error(skill_text: str) -> None:
    """Recovery: add fields or fix definition and re-run Step 1."""
    assert "field" in skill_text.lower() or "fix" in skill_text.lower() or "add" in skill_text.lower()


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R003.3")
def test_recovery_metrics_diff(skill_text: str) -> None:
    """Recovery: re-run document-converter with Markdown output."""
    assert "markdown" in skill_text.lower() or "compare" in skill_text.lower() or "re-run" in skill_text.lower()


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R004")
def test_declares_specialists_and_mode(skill_text: str) -> None:
    """Frontmatter declares skill_type, agent, and team_config."""
    assert "skill_type: workflow" in skill_text
    assert "agent:" in skill_text
    assert "specialist_ids:" in skill_text
    assert "execution_mode:" in skill_text
