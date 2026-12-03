"""US-FACTOR-EXPOSURE-MONITOR: the defined-factor exposure snapshot workflow."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _workflow_skill import Workflow  # noqa: E402


@pytest.fixture(scope="module")
def wf() -> Workflow:
    return Workflow("factor-exposure-monitor")


@pytest.mark.spec("US-FACTOR-EXPOSURE-MONITOR-R001.1")
def test_step0_ingest(wf: Workflow) -> None:
    """Step 0 ingests market data for the portfolio universe covering the date range."""
    wf.check_skill_step(
        0,
        "quant-data-ingest",
        ["workflow inputs", "portfolio"],
        "normalized_market_dataset",
    )
    assert "portfolio universe" in wf.numbered()[0]
    assert "covers the requested date range" in wf.numbered()[0]


@pytest.mark.spec("US-FACTOR-EXPOSURE-MONITOR-R001.2")
def test_step1_exposure(wf: Workflow) -> None:
    """Step 1 measures exposure with the supplied factor set and reports a loading per factor."""
    wf.check_skill_step(
        1,
        "qlib-backtester",
        ["normalized_market_dataset", "factor set"],
        "factor_exposure_report",
    )
    assert "loading for each supplied factor" in wf.numbered()[1]


@pytest.mark.spec("US-FACTOR-EXPOSURE-MONITOR-R002")
def test_scope_boundaries(wf: Workflow) -> None:
    """The output is the exposure report only; no factor discovery and no trades."""
    out = " ".join(wf.section("Output").split())
    assert out.startswith("Return `factor_exposure_report`.")
    assert "Does not discover new factors or place trades" in out


@pytest.mark.spec("US-FACTOR-EXPOSURE-MONITOR-R003.1")
def test_recovery_missing_instruments(wf: Workflow) -> None:
    """Dataset gaps are recovered by correcting the ticker list and re-running Step 0."""
    wf.check_recovery(
        "Dataset has gaps",
        "Correct the ticker list",
        "re-run Step 0",
        "`$quant-data-ingest`",
    )


@pytest.mark.spec("US-FACTOR-EXPOSURE-MONITOR-R003.2")
def test_recovery_backtest_fail(wf: Workflow) -> None:
    """A factor missing from the report is recovered by verifying definitions and re-running Step 1."""
    wf.check_recovery(
        "factor is missing",
        "Verify the factor definitions are valid",
        "factor set input",
        "re-run Step 1",
    )


@pytest.mark.spec("US-FACTOR-EXPOSURE-MONITOR-R003.3")
def test_recovery_scope_creep(wf: Workflow) -> None:
    """A request to find new factors is declined because only supplied factors are measured."""
    wf.check_recovery("find new factors", "Decline", "only measures supplied factors")
    assert len(wf.recovery()) == 3


@pytest.mark.spec("US-FACTOR-EXPOSURE-MONITOR-R004")
def test_declares_specialists_and_mode(wf: Workflow) -> None:
    """The frontmatter declares the workflow type, agent, sequential mode and two specialists."""
    wf.check_declares("sequential", ["quant-data-ingest", "qlib-backtester"])
    wf.check_depends_chain()
