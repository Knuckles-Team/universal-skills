"""US-AUTOMATED-TEARSHEET: the single-strategy backtest and tearsheet workflow."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _workflow_skill import Workflow  # noqa: E402


@pytest.fixture(scope="module")
def wf() -> Workflow:
    return Workflow("automated-tearsheet")


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R001.1")
def test_step0_ingest(wf: Workflow) -> None:
    """Step 0 ingests market data for the universe and date range."""
    wf.check_skill_step(
        0, "quant-data-ingest", ["workflow inputs"], "normalized_market_dataset"
    )
    assert "covers every instrument and the benchmark" in wf.numbered()[0]


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R001.2")
def test_step1_backtest(wf: Workflow) -> None:
    """Step 1 backtests the strategy and reports return, drawdown and benchmark-relative metrics."""
    wf.check_skill_step(
        1,
        "qlib-backtester",
        ["normalized_market_dataset", "strategy definition"],
        "backtest_report",
    )
    assert "return, drawdown and benchmark-relative metrics" in wf.numbered()[1]


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R001.3")
def test_step2_tearsheet(wf: Workflow) -> None:
    """Step 2 renders the report as a Markdown or PDF tearsheet with the same metrics."""
    wf.check_skill_step(
        2, "document-converter", ["backtest_report"], "tearsheet_document"
    )
    assert "Markdown or PDF" in wf.numbered()[2]
    assert "same metrics as the report" in wf.numbered()[2]


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R002")
def test_forbids_live_trades(wf: Workflow) -> None:
    """The output section forbids live trades and returns the report and tearsheet."""
    wf.check_output_phrase("Do not place or recommend live trades")
    assert "backtest_report" in wf.section("Output")
    assert "tearsheet_document" in wf.section("Output")


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R003.1")
def test_recovery_missing_instruments(wf: Workflow) -> None:
    """Missing instruments are recovered by correcting the ticker list and re-running Step 0."""
    wf.check_recovery("misses instruments", "Correct the ticker list", "re-run Step 0")


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R003.2")
def test_recovery_backtest_error(wf: Workflow) -> None:
    """A strategy error is recovered by adding fields or fixing the definition and re-running Step 1."""
    wf.check_recovery(
        "Backtest errors",
        "Add the required fields",
        "fix the definition",
        "re-run Step 1",
    )


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R003.3")
def test_recovery_metrics_diff(wf: Workflow) -> None:
    """Differing metrics are recovered by re-running the converter with Markdown output and comparing."""
    wf.check_recovery(
        "metrics differ", "Re-run `$document-converter`", "Markdown output", "compare"
    )
    assert len(wf.recovery()) == 3


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R004")
def test_declares_specialists_and_mode(wf: Workflow) -> None:
    """The frontmatter declares the workflow type, agent, sequential mode and three specialists."""
    wf.check_declares(
        "sequential", ["quant-data-ingest", "qlib-backtester", "document-converter"]
    )
    wf.check_depends_chain()
