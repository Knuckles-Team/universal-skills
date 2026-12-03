"""US-EARNINGS-CALENDAR-PIPELINE: the earnings-date discovery and structured ingestion workflow."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _workflow_skill import Workflow  # noqa: E402


@pytest.fixture(scope="module")
def wf() -> Workflow:
    return Workflow("earnings-calendar-pipeline")


@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R001.1")
def test_step0_web_search(wf: Workflow) -> None:
    """Step 0 searches for earnings dates given the ticker universe and lookahead window."""
    wf.check_skill_step(
        0, "web-search", ["workflow inputs"], "earnings_date_source_packet"
    )
    assert "ticker universe and lookahead window" in wf.numbered()[0]
    assert "source URL and a date for each ticker" in wf.numbered()[0]


@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R001.2")
def test_step1_ingest(wf: Workflow) -> None:
    """Step 1 normalizes the packet into Timeseries Memory, one row per ticker and date."""
    wf.check_skill_step(
        1,
        "quant-data-ingest",
        ["earnings_date_source_packet"],
        "normalized_earnings_calendar",
    )
    assert "Timeseries Memory" in wf.numbered()[1]
    assert "one row per ticker and date" in wf.numbered()[1]


@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R002")
def test_scope_boundaries(wf: Workflow) -> None:
    """The output is the normalized calendar only; no surprise forecasts and no trading."""
    out = " ".join(wf.section("Output").split())
    assert out.startswith("Return `normalized_earnings_calendar`.")
    assert "Does not forecast surprises or trade" in out
    assert "earnings_date_source_packet" not in out


@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R003.1")
def test_recovery_no_date(wf: Workflow) -> None:
    """A ticker without a date is recovered by widening the lookahead or searching investor relations."""
    wf.check_recovery(
        "no date", "Widen the lookahead", "investor-relations", "`$web-search`"
    )


@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R003.2")
def test_recovery_mixed_dates(wf: Workflow) -> None:
    """Mixed date formats are recovered by normalizing to ISO 8601 and re-invoking the ingest."""
    wf.check_recovery("Ingest rejects", "ISO 8601", "re-invoke `$quant-data-ingest`")


@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R003.3")
def test_recovery_scope_creep(wf: Workflow) -> None:
    """A request to forecast surprises is declined because only reported dates are ingested."""
    wf.check_recovery(
        "forecast surprises", "Decline the extra scope", "only ingests reported dates"
    )
    assert len(wf.recovery()) == 3


@pytest.mark.spec("US-EARNINGS-CALENDAR-PIPELINE-R004")
def test_declares_specialists_and_mode(wf: Workflow) -> None:
    """The frontmatter declares the workflow type, agent, sequential mode and two specialists."""
    wf.check_declares("sequential", ["web-search", "quant-data-ingest"])
    wf.check_depends_chain()
