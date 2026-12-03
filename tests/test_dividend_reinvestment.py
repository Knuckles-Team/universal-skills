"""US-DIVIDEND-REINVESTMENT: the dividend audit and reinvestment workflow."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _workflow_skill import FLEET_TOOLS, Workflow  # noqa: E402


@pytest.fixture(scope="module")
def wf() -> Workflow:
    return Workflow("dividend-reinvestment")


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R001.1")
def test_step1_auditor(wf: Workflow) -> None:
    """Step 1 audits dividend receipts with the data-fetcher; each has an amount and date."""
    wf.check_agent_step(
        1, "data-fetcher", ["graph_query", "sx_search"], "dividend-ledger-receipts"
    )
    assert wf.step(1).title == "Dividend Payment Auditor"
    assert (
        "at least one cash dividend payout with an amount and date" in wf.numbered()[0]
    )


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R001.2")
def test_step2_solver(wf: Workflow) -> None:
    """Step 2 names each under-allocated holding with its weight deficit."""
    wf.check_agent_step(
        2, "compute-engine", ["graph_analyze"], "reinvestment-weight-adjustments"
    )
    assert wf.step(2).depends_on == ["dividend-payment-auditor"]
    assert "each under-allocated holding with its weight deficit" in wf.numbered()[1]


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R001.3")
def test_step3_sizing(wf: Workflow) -> None:
    """Step 3 sizes buy lots whose total cost stays within the dividend cash balance."""
    wf.check_agent_step(
        3, "risk-assessor", ["graph_query", "graph_analyze"], "sized-dividend-orders"
    )
    assert wf.step(3).depends_on == ["target-allocation-solver"]
    assert "does not exceed the dividend cash balance" in wf.numbered()[2]


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R001.4")
def test_step4_runner(wf: Workflow) -> None:
    """Step 4 executes the trades and logs each order with updated lot holdings."""
    wf.check_agent_step(
        4,
        "report-generator",
        ["graph_write", "document_tools"],
        "dividend-reinvestment-logs",
    )
    assert wf.step(4).depends_on == ["order-lot-sizing"]
    assert "each order with updated lot holdings" in wf.numbered()[3]


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R001.5")
def test_step5_persist(wf: Workflow) -> None:
    """Step 5 persists the records and reads them back linked to their domain entities."""
    wf.check_agent_step(
        5, "report-generator", ["graph_write"], None, tool_text="Knowledge Graph"
    )
    assert wf.step(5).depends_on == ["reinvest-order-runner"]
    assert "reinvestment records linked to their domain entities" in wf.numbered()[4]
    assert len(wf.steps()) == 5


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R002")
def test_balance_safety(wf: Workflow) -> None:
    """Order cost is capped at the dividend cash balance before any trade runs."""
    sizing, runner = wf.step(3), wf.step(4)
    assert "matching the cash balance" in sizing.text
    assert runner.depends_on == [wf.step(3).title.lower().replace(" ", "-")]
    wf.check_recovery(
        "exceed available cash", "fresh quotes", "before any trade is executed"
    )


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R003.1")
def test_recovery_empty_receipts(wf: Workflow) -> None:
    """Empty receipts are recovered by widening the date range and re-invoking the auditor."""
    wf.check_recovery(
        "No dividend receipts",
        "Widen the dividend date range",
        "re-invoke the auditor",
        "stop the workflow",
    )


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R003.2")
def test_recovery_solver_fail(wf: Workflow) -> None:
    """A failing solver is recovered by adjusting target weights or using a fallback allocation."""
    wf.check_recovery(
        "solver fails",
        "Adjust the target weights",
        "fallback allocation",
        "re-run Step 2",
    )


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R003.3")
def test_recovery_order_fail(wf: Workflow) -> None:
    """A failed order is retried with a corrected size or as a limit order, for the failed lots only."""
    wf.check_recovery(
        "Trade execution fails",
        "corrected order size",
        "limit order",
        "only the failed lots",
    )
    assert len(wf.recovery()) >= 3


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R004")
def test_declares_specialists_and_tools(wf: Workflow) -> None:
    """The frontmatter declares parallel mode, four specialist agents and their tools."""
    wf.check_declares("parallel", list(FLEET_TOOLS), FLEET_TOOLS)
    assert all(set(s.tools) <= set(FLEET_TOOLS[s.agent or ""]) for s in wf.steps())
    wf.check_depends_chain()
