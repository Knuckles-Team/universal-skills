"""US-BENCHMARK-TRACKING-ERROR: the tracking error, attribution and drift alert workflow."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _workflow_skill import FLEET_TOOLS, Workflow  # noqa: E402


@pytest.fixture(scope="module")
def wf() -> Workflow:
    return Workflow("benchmark-tracking-error")


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R001.1")
def test_step1_returns(wf: Workflow) -> None:
    """Step 1 collects returns with the data-fetcher and aligns holdings and index dates."""
    wf.check_agent_step(
        1, "data-fetcher", ["graph_query", "sx_search"], "benchmark-price-returns"
    )
    assert wf.step(1).title == "Benchmark Returns Collector"
    assert "aligned daily dates for holdings and the index" in wf.numbered()[0]


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R001.2")
def test_step2_tracking_error(wf: Workflow) -> None:
    """Step 2 computes tracking error and active share with the compute-engine."""
    wf.check_agent_step(
        2, "compute-engine", ["graph_analyze"], "rolling-tracking-errors"
    )
    assert wf.step(2).depends_on == ["benchmark-returns-collector"]
    assert "both tracking error and active share values" in wf.numbered()[1]


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R001.3")
def test_step3_attribution(wf: Workflow) -> None:
    """Step 3 splits asset selection from style effects and the parts sum to the active return."""
    wf.check_agent_step(
        3,
        "risk-assessor",
        ["graph_query", "graph_analyze"],
        "style-returns-attribution",
    )
    assert wf.step(3).depends_on == ["tracking-error-calculator"]
    assert "splits asset selection from style effects" in wf.numbered()[2]
    assert "sum to the active return" in wf.numbered()[2]


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R001.4")
def test_step4_alerts(wf: Workflow) -> None:
    """Step 4 dispatches drift alerts and lists each bound checked and whether it was breached."""
    wf.check_agent_step(
        4,
        "report-generator",
        ["graph_write", "document_tools"],
        "portfolio-drift-verdicts",
    )
    assert wf.step(4).depends_on == ["return-attribution-engine"]
    assert "each bound checked and whether it was breached" in wf.numbered()[3]


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R001.5")
def test_step5_persist(wf: Workflow) -> None:
    """Step 5 persists the outputs and reads the verdicts back with graph_query."""
    wf.check_agent_step(
        5, "report-generator", ["graph_write"], None, tool_text="Knowledge Graph"
    )
    assert wf.step(5).depends_on == ["drift-alert-dispatch"]
    assert "`graph_query` for the new nodes returns the verdicts" in wf.numbered()[4]
    assert len(wf.steps()) == 5


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R002")
def test_declares_specialists_and_tools(wf: Workflow) -> None:
    """The frontmatter declares parallel mode, four specialist agents and their tools."""
    wf.check_declares("parallel", list(FLEET_TOOLS), FLEET_TOOLS)
    assert all(set(s.tools) <= set(FLEET_TOOLS[s.agent or ""]) for s in wf.steps())
    wf.check_depends_chain()


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R003.1")
def test_recovery_misaligned(wf: Workflow) -> None:
    """Misaligned series are reindexed to the shared dates before Step 2."""
    wf.check_recovery(
        "misaligned",
        "Reindex both series",
        "shared dates before Step 2",
        "drop non-overlapping days",
    )


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R003.2")
def test_recovery_nan(wf: Workflow) -> None:
    """A NaN tracking error is recovered by shortening the window or extending the lookback."""
    wf.check_recovery(
        "NaN", "Shorten the window or extend the lookback", "re-run Step 2"
    )


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R003.3")
def test_recovery_attr_sum(wf: Workflow) -> None:
    """An attribution that does not sum is recovered by adding the missing style factors."""
    wf.check_recovery(
        "does not sum", "Add the missing style factor returns", "re-run Step 3"
    )


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R003.4")
def test_recovery_alerts(wf: Workflow) -> None:
    """Undelivered alerts are recovered by confirming the delivery tool and writing verdicts to the report."""
    wf.check_recovery(
        "not dispatched",
        "Confirm the delivery tool is available",
        "write the verdicts to the report",
    )
    assert len(wf.recovery()) == 4
