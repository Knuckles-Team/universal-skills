"""US-ALPHA-FACTOR-MINING: the three-factor-set fusion workflow."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _workflow_skill import Workflow  # noqa: E402

TOOLS = {
    "data-fetcher": ["graph_query", "sx_search"],
    "compute-engine": ["graph_analyze"],
    "risk-assessor": ["graph_query", "graph_analyze"],
    "report-generator": ["graph_write", "document_tools"],
}


@pytest.fixture(scope="module")
def wf() -> Workflow:
    return Workflow("alpha-factor-mining")


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R001.1")
def test_step1_technical(wf: Workflow) -> None:
    """Step 1 computes technical factors with the data-fetcher; none may be an empty series."""
    wf.check_agent_step(
        1, "data-fetcher", ["graph_query", "sx_search"], "technical-factors"
    )
    assert (
        "momentum, RSI and mean-reversion columns with no empty series"
        in wf.numbered()[0]
    )


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R001.2")
def test_step2_fundamental(wf: Workflow) -> None:
    """Step 2 computes fundamental factors with the compute-engine."""
    wf.check_agent_step(2, "compute-engine", ["graph_analyze"], "fundamental-factors")
    assert "PE, debt-to-equity and gross margin" in wf.numbered()[1]


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R001.3")
def test_step3_sentiment(wf: Workflow) -> None:
    """Step 3 scores sentiment with the risk-assessor, one score per instrument and date."""
    wf.check_agent_step(
        3, "risk-assessor", ["graph_query", "graph_analyze"], "sentiment-factors"
    )
    assert "score per instrument and date" in wf.numbered()[2]


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R001.4")
def test_step4_fusion(wf: Workflow) -> None:
    """Step 4 fuses the three factor sets; it waits for all three and removes collinear factors."""
    wf.check_agent_step(
        4,
        "report-generator",
        ["graph_write", "document_tools"],
        "optimized-portfolio-weights",
    )
    assert wf.step(4).depends_on == [
        "technical-alpha",
        "fundamental-alpha",
        "sentiment-alpha",
    ]
    assert "sum to the target exposure" in wf.numbered()[3]
    assert "removed collinear factors" in wf.numbered()[3]


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R001.5")
def test_step5_persist(wf: Workflow) -> None:
    """Step 5 persists to the graph after fusion and reads the portfolio back."""
    wf.check_agent_step(
        5,
        "report-generator",
        ["graph_write"],
        None,
        tool_text="Persist workflow results",
    )
    assert wf.step(5).depends_on == ["Factor Fusion"]
    assert "`graph_query`" in wf.numbered()[4]
    assert "optimized portfolio" in wf.numbered()[4]


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R002")
def test_declares_specialists_and_tools(wf: Workflow) -> None:
    """The frontmatter declares parallel mode, four specialists and their tool assignments."""
    wf.check_declares("parallel", list(TOOLS), TOOLS)
    for step in wf.steps():
        assert set(step.tools) <= set(TOOLS[step.agent or ""])


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R003.1")
def test_recovery_empty_factor(wf: Workflow) -> None:
    """An empty factor series is recovered by narrowing the universe and re-running that factor's step."""
    wf.check_recovery(
        "series is empty",
        "Narrow the universe",
        "instruments with data",
        "re-run that factor's step",
    )


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R003.2")
def test_recovery_collinearity(wf: Workflow) -> None:
    """Collinearity is recovered by dropping the weaker factor and re-running Step 4."""
    wf.check_recovery("collinearity", "Drop the weaker factor", "re-run Step 4")


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R003.3")
def test_recovery_infeasible(wf: Workflow) -> None:
    """Infeasible weights are recovered by relaxing the risk budget and re-solving."""
    wf.check_recovery("infeasible weights", "Relax the risk budget", "re-solve")


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R003.4")
def test_recovery_kg_write(wf: Workflow) -> None:
    """A rejected KG write is recovered by adding the missing fields and calling graph_write again."""
    wf.check_recovery(
        "KG write rejected", "Add the missing fields", "`graph_write` again"
    )
    assert len(wf.recovery()) == 4


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R004")
def test_fuses_and_optimizes(wf: Workflow) -> None:
    """The three factor steps run unblocked and in parallel; fusion joins them and optimizes weights."""
    edges = dict(wf.check_depends_chain())
    assert edges[1] == [] and edges[2] == [] and edges[3] == []
    assert sorted(edges[4]) == [
        "fundamental-alpha",
        "sentiment-alpha",
        "technical-alpha",
    ]
    fusion = wf.step(4).text
    assert "correlation testing" in fusion and "multi-collinearity" in fusion
    assert "mean-variance optimization" in fusion
