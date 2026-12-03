"""US-FACTOR-MODEL-PROJECT: the three-factor regression project workflow."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _workflow_skill import Workflow  # noqa: E402


@pytest.fixture(scope="module")
def wf() -> Workflow:
    return Workflow("factor-model-project")


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R001.1")
def test_step1_french(wf: Workflow) -> None:
    """Step 1 downloads the Fama-French factors with data-science-mcp and aligns the date index."""
    wf.check_agent_step(
        1,
        "quant_researcher",
        ["data-science-mcp"],
        "factor-returns",
        tool_text="Fama-French 3-factor",
    )
    assert (
        "Mkt-RF, SMB, HML and RF columns with an aligned date index" in wf.numbered()[0]
    )
    assert "Kenneth French" in wf.numbered()[0]


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R001.2")
def test_step2_returns(wf: Workflow) -> None:
    """Step 2 pulls returns through yfinance and verifies excess returns equal returns minus RF."""
    wf.check_agent_step(
        2,
        "quant_developer",
        ["data-science-mcp"],
        "excess-returns",
        tool_text="yfinance",
    )
    assert "returns minus RF" in wf.numbered()[1]
    assert "same dates" in wf.numbered()[1]


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R001.3")
def test_step3_ols(wf: Workflow) -> None:
    """Step 3 regresses with OLS in statsmodels after both data steps."""
    wf.check_agent_step(
        3, "quant_researcher", [], "factor-loadings", tool_text="OLS via statsmodels"
    )
    assert wf.step(3).depends_on == ["Step 1", "Step 2"]
    assert "coefficients, t-stats and R-squared" in wf.numbered()[2]


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R001.4")
def test_step4_interpret(wf: Workflow) -> None:
    """Step 4 states the market, size and value tilt and what the model does not explain."""
    wf.check_agent_step(
        4,
        "quant_researcher",
        [],
        "factor-interpretation",
        tool_text="market/size/value tilt",
    )
    assert "market, size and value tilt" in wf.numbered()[3]
    assert "does not explain" in wf.numbered()[3]


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R001.5")
def test_step5_github(wf: Workflow) -> None:
    """Step 5 publishes a repository with a what-didn't-work section and verifies the URL loads."""
    wf.check_agent_step(
        5, "quant_developer", [], "github-repo-url", tool_text="what didn't work"
    )
    assert "`github-repo-url` loads" in wf.numbered()[4]
    assert "README" in wf.numbered()[4]


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R001.6")
def test_step6_persist(wf: Workflow) -> None:
    """Step 6 persists with graph_write and reads the project node back with graph_query."""
    wf.check_agent_step(
        6, "quant_researcher", ["graph_write"], None, tool_text="Persist the project"
    )
    assert (
        "`graph_query` returns the project node linked to the portfolio"
        in wf.numbered()[5]
    )
    assert len(wf.steps()) == 6


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R002")
def test_verifications(wf: Workflow) -> None:
    """Every step has a verify clause and the steps form a dependency chain."""
    assert len(wf.numbered()) == len(wf.steps()) == 6
    assert all("Verify that" in line for line in wf.numbered())
    edges = dict(wf.check_depends_chain())
    assert edges[3] == ["step-1", "step-2"]
    assert edges[6] == ["step-5"]


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R003.1")
def test_recovery_date_alignment(wf: Workflow) -> None:
    """Misaligned monthly factors and daily returns are resampled to monthly before the regression."""
    wf.check_recovery(
        "Date indices", "Resample the returns to monthly frequency", "before regression"
    )


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R003.2")
def test_recovery_ols(wf: Workflow) -> None:
    """A very low R-squared is recovered by checking the ticker and window and reporting honestly."""
    wf.check_recovery(
        "low R-squared",
        "Check the asset ticker and sample window",
        "report the result honestly",
    )


@pytest.mark.spec("US-FACTOR-MODEL-PROJECT-R003.3")
def test_recovery_github(wf: Workflow) -> None:
    """A failed push is recovered by checking authentication and choosing an unused repository name."""
    wf.check_recovery(
        "Push to GitHub fails", "gh auth status", "unused repo name", "pushing again"
    )
    assert len(wf.recovery()) == 3
