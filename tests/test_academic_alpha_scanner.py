"""US-ACADEMIC-ALPHA-SCANNER: the academic alpha screening workflow."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _workflow_skill import Workflow  # noqa: E402


@pytest.fixture(scope="module")
def wf() -> Workflow:
    return Workflow("academic-alpha-scanner")


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R001.1")
def test_step0_scholarx(wf: Workflow) -> None:
    """Step 0 invokes scholarx-operations and yields a non-empty paper_source_packet."""
    wf.check_skill_step(
        0, "scholarx-operations", ["workflow inputs"], "paper_source_packet"
    )
    assert "non-empty" in wf.numbered()[0]
    assert "source identifier" in wf.numbered()[0]


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R001.2")
def test_step1_citation_audit(wf: Workflow) -> None:
    """Step 1 audits the packet and gives every cited claim a supported or unsupported verdict."""
    wf.check_skill_step(
        1, "citation-auditor", ["paper_source_packet"], "evidence_audit"
    )
    assert "supported or unsupported verdict for every cited claim" in wf.numbered()[1]


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R001.3")
def test_step2_factor_extraction(wf: Workflow) -> None:
    """Step 2 extracts hypotheses from the packet and the audit, each citing a packet paper."""
    wf.check_skill_step(
        2,
        "factor-hypothesis-extractor",
        ["paper_source_packet", "evidence_audit"],
        "candidate_factor_hypotheses",
    )
    assert "cites a paper from the packet" in wf.numbered()[2]


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R001.4")
def test_step3_data_ingest(wf: Workflow) -> None:
    """Step 3 ingests market data for the hypotheses, covering the universe and date range."""
    wf.check_skill_step(
        3,
        "quant-data-ingest",
        ["candidate_factor_hypotheses"],
        "normalized_market_dataset",
    )
    assert "requested universe and date range" in wf.numbered()[3]


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R001.5")
def test_step4_backtest(wf: Workflow) -> None:
    """Step 4 backtests the hypotheses on the dataset and recommends no live trade."""
    wf.check_skill_step(
        4,
        "qlib-backtester",
        ["candidate_factor_hypotheses", "normalized_market_dataset"],
        "backtest_report",
    )
    assert "assumptions and limitations" in wf.numbered()[4]
    assert "no live trade is recommended" in wf.numbered()[4]
    assert [s.skill for s in wf.steps()] == wf.meta["team_config"]["specialist_ids"]


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R002")
def test_forbids_live_trades(wf: Workflow) -> None:
    """The output section forbids live trades and returns the four screening outputs."""
    wf.check_output_phrase("Do not place or recommend live trades")
    for name in (
        "paper_source_packet",
        "evidence_audit",
        "candidate_factor_hypotheses",
        "backtest_report",
    ):
        assert name in wf.section("Output")


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R003.1")
def test_recovery_empty_papers(wf: Workflow) -> None:
    """An empty packet is recovered by widening the date range or dropping a filter and re-invoking."""
    wf.check_recovery(
        "paper_source_packet` is empty",
        "Widen the date range",
        "drop a source filter",
        "re-invoke",
    )


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R003.2")
def test_recovery_no_evidence(wf: Workflow) -> None:
    """Hypotheses without evidence links are recovered by dropping unsupported papers."""
    wf.check_recovery(
        "lack evidence links",
        "Drop the unsupported papers",
        "re-invoke `$factor-hypothesis-extractor`",
    )


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R003.3")
def test_recovery_missing_instruments(wf: Workflow) -> None:
    """A dataset missing instruments is recovered by correcting the ticker list and re-running Step 3."""
    wf.check_recovery(
        "misses the requested universe", "Correct the ticker list", "re-run Step 3"
    )


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R003.4")
def test_recovery_backtest_fail(wf: Workflow) -> None:
    """A backtest that cannot start is recovered by re-ingesting at the right frequency."""
    wf.check_recovery(
        "Backtest fails to start", "Re-ingest", "frequency", "new date coverage"
    )
    assert len(wf.recovery()) == 4


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R004")
def test_declares_specialists_and_mode(wf: Workflow) -> None:
    """The frontmatter declares the workflow type, agent, sequential mode and five specialists."""
    wf.check_declares(
        "sequential",
        [
            "scholarx-operations",
            "citation-auditor",
            "factor-hypothesis-extractor",
            "quant-data-ingest",
            "qlib-backtester",
        ],
    )
    wf.check_depends_chain()
