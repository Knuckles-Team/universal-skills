"""US-FACTOR-MODEL-PROJECT: Fama-French 3-factor model replication."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "factor-model-project"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R001.1")
def test_step1_french(skill_text: str) -> None:
    """Step 1: Download Fama-French factors."""
    assert "french" in skill_text.lower() or "kenneth" in skill_text.lower()
    assert "data-science-mcp" in skill_text
    assert "mkt-rf" in skill_text.lower() or "mkt" in skill_text.lower()


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R001.2")
def test_step2_returns(skill_text: str) -> None:
    """Step 2: Pull asset returns via yfinance."""
    assert "yfinance" in skill_text or "data-science-mcp" in skill_text
    assert "excess-returns" in skill_text


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R001.3")
def test_step3_ols(skill_text: str) -> None:
    """Step 3: OLS regression."""
    assert "ols" in skill_text.lower() or "statsmodels" in skill_text
    assert "factor-loadings" in skill_text
    assert "t-stats" in skill_text or "r-squared" in skill_text.lower()


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R001.4")
def test_step4_interpret(skill_text: str) -> None:
    """Step 4: Interpret loadings."""
    assert "factor-interpretation" in skill_text
    assert "market" in skill_text.lower() and "size" in skill_text.lower() and "value" in skill_text.lower()


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R001.5")
def test_step5_github(skill_text: str) -> None:
    """Step 5: Publish to GitHub."""
    assert "github" in skill_text.lower()
    assert "github-repo-url" in skill_text


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R001.6")
def test_step6_persist(skill_text: str) -> None:
    """Step 6: KG Persistence."""
    assert "graph_write" in skill_text
    assert "graph_query" in skill_text


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R002")
def test_verifications(skill_text: str) -> None:
    """Every step has a verify clause."""
    verify_count = skill_text.lower().count("verify")
    assert verify_count >= 6


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R003.1")
def test_recovery_french_download(skill_text: str) -> None:
    """Recovery: check asset ticker and sample window for low R-squared."""
    assert "ticker" in skill_text.lower() or "window" in skill_text.lower()


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R003.2")
def test_recovery_ols(skill_text: str) -> None:
    """Recovery: check asset ticker and sample window, report honestly."""
    assert "report" in skill_text.lower() or "honestly" in skill_text.lower() or "check" in skill_text.lower()


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R003.3")
def test_recovery_github(skill_text: str) -> None:
    """Recovery: retry with corrected repo name."""
    assert "retry" in skill_text.lower() or "correct" in skill_text.lower() or "repo" in skill_text.lower()
