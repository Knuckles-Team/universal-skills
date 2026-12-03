"""US-CRYPTO-ARBITRAGE: the crypto pair arbitrage workflow with a pre-trade risk gate."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _workflow_skill import FLEET_TOOLS, Workflow  # noqa: E402


@pytest.fixture(scope="module")
def wf() -> Workflow:
    return Workflow("crypto-arbitrage")


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R001.1")
def test_step1_pair_scan(wf: Workflow) -> None:
    """Step 1 scans for cointegrated pairs with the data-fetcher and the cointegration analyzer."""
    wf.check_agent_step(
        1,
        "data-fetcher",
        ["graph_query", "sx_search"],
        None,
        tool_text="CointegrationAnalyzer",
    )
    assert "cross_market_arb.py" in wf.step(1).text
    assert "at least one pair with a cointegration statistic" in wf.numbered()[0]


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R001.2")
def test_step2_ou_estimate(wf: Workflow) -> None:
    """Step 2 estimates mean reversion; each pair has a finite reversion speed and half-life."""
    wf.check_agent_step(
        2, "compute-engine", ["graph_analyze"], None, tool_text="Ornstein-Uhlenbeck"
    )
    assert wf.step(2).depends_on == ["pair-scan"]
    assert "finite reversion speed and half-life" in wf.numbered()[1]


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R001.3")
def test_step3_onchain(wf: Workflow) -> None:
    """Step 3 reads whale alerts, funding rates and DEX volumes through the on-chain analytics."""
    wf.check_agent_step(
        3,
        "risk-assessor",
        ["graph_query", "graph_analyze"],
        None,
        tool_text="OnChainAnalytics",
    )
    assert "crypto_connector.py" in wf.step(3).text
    for signal in ("whale alerts", "funding rates", "DEX volumes"):
        assert signal in wf.step(3).text
    assert "a value for each of the three signals" in wf.numbered()[2]


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R001.4")
def test_step4_risk_check(wf: Workflow) -> None:
    """Step 4 validates pre-trade risk and requires an explicit pass before any order."""
    wf.check_agent_step(
        4,
        "report-generator",
        ["graph_write", "document_tools"],
        None,
        tool_text="emerald_risk_drawdown_check()",
    )
    assert "explicit pass before any order is placed" in wf.numbered()[3]


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R001.5")
def test_step5_execute(wf: Workflow) -> None:
    """Step 5 submits both legs and each returns an order ID and a status."""
    wf.check_agent_step(
        5,
        "data-fetcher",
        ["graph_query", "sx_search"],
        None,
        tool_text="emerald_orders_submit(...)",
    )
    assert "both legs" in wf.step(5).text
    assert "both legs return an order ID and a status" in wf.numbered()[4]


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R001.6")
def test_step6_persist(wf: Workflow) -> None:
    """Step 6 persists the run and reads the arbitrage node back with graph_query."""
    wf.check_agent_step(
        6, "report-generator", ["graph_write"], None, tool_text="Knowledge Graph"
    )
    assert wf.step(6).depends_on == ["execute-arb"]
    assert "stored arbitrage node" in wf.numbered()[5]
    assert len(wf.steps()) == 6


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R002")
def test_risk_gate(wf: Workflow) -> None:
    """Execution waits for the risk check, which waits for the pair, mean-reversion and on-chain results."""
    edges = dict(wf.check_depends_chain())
    assert edges[4] == ["ou-estimate", "on-chain-check"]
    assert edges[5] == ["risk-check"]
    assert "only after the risk check passed" in wf.numbered()[4]
    assert "before any order is placed" in wf.numbered()[3]
    execution = wf.section("Execution")
    assert execution.index("Step 4 — Risk Check") < execution.index(
        "Step 5 — Execute Arb"
    )
    assert "in parallel):** Step 1 — Pair Scan; Step 3 — On Chain Check" in execution


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R003.1")
def test_recovery_risk_check(wf: Workflow) -> None:
    """A failed risk check blocks orders, reduces size and re-runs the check."""
    wf.check_recovery(
        "Risk check fails",
        "Do not submit orders",
        "reduce position size",
        "rerun `emerald_risk_drawdown_check()`",
    )


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R003.2")
def test_recovery_one_leg(wf: Workflow) -> None:
    """A single filled leg is closed or hedged and the unfilled leg is recorded in the report."""
    wf.check_recovery(
        "one leg fills",
        "Close or hedge the filled leg",
        "emerald_orders_submit(...)",
        "record the unfilled leg in the report",
    )


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R003.3")
def test_recovery_no_pairs(wf: Workflow) -> None:
    """No pairs found is recovered by extending the lookback window or adding exchanges."""
    wf.check_recovery(
        "No pairs found",
        "Extend the lookback window in Step 1",
        "add exchanges to the scan",
    )


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R003.4")
def test_recovery_rejected(wf: Workflow) -> None:
    """A rejected order is recovered by checking credentials and balances and resubmitting."""
    wf.check_recovery(
        "rejected",
        "Check the exchange credentials and balances",
        "resubmit with a corrected size",
    )
    assert len(wf.recovery()) == 4


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R004")
def test_declares_specialists_and_tools(wf: Workflow) -> None:
    """The frontmatter declares parallel mode, four specialist agents and their tools."""
    wf.check_declares("parallel", list(FLEET_TOOLS), FLEET_TOOLS)
    assert all(set(s.tools) <= set(FLEET_TOOLS[s.agent or ""]) for s in wf.steps())
