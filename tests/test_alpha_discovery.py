"""US-ALPHA-DISCOVERY: the automated alpha mining workflow."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _workflow_skill import Workflow, slug  # noqa: E402


@pytest.fixture(scope="module")
def wf() -> Workflow:
    return Workflow("alpha-discovery")


def _check_tool_step(
    wf: Workflow, number: int, title: str, call: str, verify: str
) -> None:
    step = wf.step(number)
    assert step.title == title
    assert f"Tool: `{call}" in step.text
    line = wf.numbered()[number - 1]
    assert call.split("(")[0] in line
    assert "Verify that" in line and verify in line


@pytest.mark.spec("US-ALPHA-DISCOVERY-R001.1")
def test_step1_data_ingest(wf: Workflow) -> None:
    """Step 1 fetches one-year history and verifies rows for every requested symbol."""
    _check_tool_step(
        wf,
        1,
        "data-ingest",
        'emerald_exchange_get_historical(symbol=..., period="1y")',
        "rows for every symbol requested",
    )


@pytest.mark.spec("US-ALPHA-DISCOVERY-R001.2")
def test_step2_feature_engineering(wf: Workflow) -> None:
    """Step 2 scores alpha factors and verifies each carries IC and IR values."""
    _check_tool_step(
        wf,
        2,
        "feature-engineering",
        "emerald_signals_alpha(ticker=...)",
        "IC and IR values",
    )


@pytest.mark.spec("US-ALPHA-DISCOVERY-R001.3")
def test_step3_regime_detection(wf: Workflow) -> None:
    """Step 3 classifies the regime as Bull, Bear, Sideways or Crisis."""
    _check_tool_step(
        wf,
        3,
        "regime-detection",
        "emerald_signals_regime(ticker=...)",
        "Bull, Bear, Sideways or Crisis",
    )


@pytest.mark.spec("US-ALPHA-DISCOVERY-R001.4")
def test_step4_signal_fusion(wf: Workflow) -> None:
    """Step 4 fuses signals and verifies one fused signal per ticker."""
    _check_tool_step(
        wf,
        4,
        "signal-fusion",
        "emerald_signals_fuse(ticker=...)",
        "one fused signal per ticker",
    )


@pytest.mark.spec("US-ALPHA-DISCOVERY-R001.5")
def test_step5_kg_persist(wf: Workflow) -> None:
    """Step 5 persists AlphaFactor and TradingSignal nodes and reads them back."""
    _check_tool_step(
        wf,
        5,
        "kg-persist",
        'graph_write(action="add_node", node_type="AlphaFactor", ...)',
        "AlphaFactor",
    )
    assert "`TradingSignal` nodes" in wf.numbered()[4]
    assert "graph_query" in wf.numbered()[4]


@pytest.mark.spec("US-ALPHA-DISCOVERY-R002")
def test_verifications_at_each_step(wf: Workflow) -> None:
    """Every numbered step carries a verification clause, one per step block."""
    lines = wf.numbered()
    assert len(lines) == len(wf.steps()) == 5
    assert all("Verify that" in line for line in lines)


@pytest.mark.spec("US-ALPHA-DISCOVERY-R003.1")
def test_recovery_empty_data(wf: Workflow) -> None:
    """Empty history is recovered by checking the symbol and re-calling with a shorter period."""
    wf.check_recovery(
        "returns empty", "Check the symbol spelling", "shorter `period`", "`3mo`"
    )


@pytest.mark.spec("US-ALPHA-DISCOVERY-R003.2")
def test_recovery_fusion_inputs(wf: Workflow) -> None:
    """Too few fusion inputs are recovered by re-running steps 2 and 3 for the ticker."""
    wf.check_recovery(
        "too few inputs",
        "Re-run steps 2 and 3",
        "that ticker",
        "before calling `emerald_signals_fuse`",
    )


@pytest.mark.spec("US-ALPHA-DISCOVERY-R003.3")
def test_recovery_graph_write(wf: Workflow) -> None:
    """A rejected graph_write is recovered by confirming arbora responds and using the exact node types."""
    wf.check_recovery(
        "is rejected",
        "Confirm the arbora MCP server responds",
        "`AlphaFactor`",
        "`TradingSignal`",
    )
    assert len(wf.recovery()) == 3


@pytest.mark.spec("US-ALPHA-DISCOVERY-R004")
def test_declares_dag_and_offload(wf: Workflow) -> None:
    """The steps form a dependency DAG ordered fetch, (alpha, regime), fusion, persist, with arbora offload."""
    edges = dict(wf.check_depends_chain())
    assert edges == {
        1: [],
        2: [slug("data-ingest")],
        3: [slug("data-ingest")],
        4: ["feature-engineering", "regime-detection"],
        5: ["signal-fusion"],
    }
    execution = wf.section("Execution")
    assert "dependency-ordered DAG" in execution
    assert "`graph_orchestrate action=execute_workflow`" in execution
    assert "After level 1:** Step 4 — signal-fusion" in execution
