"""US-FREQTRADE-STRATEGY-DEPLOY: the strategy coding, tuning, dry-run and live enablement workflow."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _workflow_skill import FLEET_TOOLS, Workflow  # noqa: E402


@pytest.fixture(scope="module")
def wf() -> Workflow:
    return Workflow("freqtrade-strategy-deploy")


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R001.1")
def test_step1_code(wf: Workflow) -> None:
    """Step 1 codes the strategy with the data-fetcher and checks it compiles."""
    wf.check_agent_step(
        1, "data-fetcher", ["graph_query", "sx_search"], "freqtrade-strategy-file"
    )
    assert "passes `python3 -m py_compile`" in wf.numbered()[0]


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R001.2")
def test_step2_hyperopt(wf: Workflow) -> None:
    """Step 2 tunes parameters with hyperopt and lists the best epoch results."""
    wf.check_agent_step(
        2,
        "compute-engine",
        ["graph_analyze"],
        "optimized-hyperparameters",
        tool_text="hyperopt",
    )
    assert wf.step(2).depends_on == ["strategy-coder"]
    assert "running `freqtrade hyperopt`" in wf.numbered()[1]
    assert "best epoch results" in wf.numbered()[1]


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R001.3")
def test_step3_dryrun(wf: Workflow) -> None:
    """Step 3 dry-runs with the risk-assessor; the exchange is connected and there are no errors."""
    wf.check_agent_step(
        3,
        "risk-assessor",
        ["graph_query", "graph_analyze"],
        "dry-run-stability-metrics",
    )
    assert wf.step(3).depends_on == ["hyperparameter-tuner"]
    assert "connected exchange and no errors" in wf.numbered()[2]


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R001.4")
def test_step4_live(wf: Workflow) -> None:
    """Step 4 enables live trading and the deployment logs show the Telegram webhook registered."""
    wf.check_agent_step(
        4, "report-generator", ["graph_write", "document_tools"], "live-deployment-logs"
    )
    assert "Telegram webhook" in wf.step(4).text
    assert "Telegram webhook registered" in wf.numbered()[3]


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R001.5")
def test_step5_persist(wf: Workflow) -> None:
    """Step 5 persists the strategy and reads the node back with graph_query."""
    wf.check_agent_step(
        5, "report-generator", ["graph_write"], None, tool_text="Knowledge Graph"
    )
    assert wf.step(5).depends_on == ["live-enable-trigger"]
    assert "new strategy node" in wf.numbered()[4]
    assert len(wf.steps()) == 5


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R002")
def test_dryrun_gate(wf: Workflow) -> None:
    """Live enablement depends on the dry run, and a disconnecting dry run blocks elevation."""
    assert wf.step(4).depends_on == ["dry-run-verify"]
    assert [s.number for s in wf.steps()] == [1, 2, 3, 4, 5]
    wf.check_recovery(
        "Dry run disconnects", "do not elevate to live until the dry run is stable"
    )


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R003.1")
def test_recovery_compile(wf: Workflow) -> None:
    """A strategy that fails to import is recompiled, fixed and regenerated."""
    wf.check_recovery(
        "fails to import", "python3 -m py_compile", "fix the error", "regenerate"
    )


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R003.2")
def test_recovery_hyperopt(wf: Workflow) -> None:
    """A hyperopt without result is recovered with data, more epochs or a relaxed search space."""
    wf.check_recovery(
        "no result",
        "freqtrade download-data",
        "increase epochs",
        "relax the search space",
        "rerunning",
    )


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R003.3")
def test_recovery_dryrun(wf: Workflow) -> None:
    """A disconnecting dry run is recovered by rechecking the exchange configuration."""
    wf.check_recovery(
        "Dry run disconnects",
        "Re-check the exchange configuration",
        "fix the strategy logic",
        "re-run the dry run",
    )
    assert len(wf.recovery()) == 3


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R004")
def test_declares_specialists_and_tools(wf: Workflow) -> None:
    """The frontmatter declares parallel mode, four specialist agents and their tools."""
    wf.check_declares("parallel", list(FLEET_TOOLS), FLEET_TOOLS)
    assert all(set(s.tools) <= set(FLEET_TOOLS[s.agent or ""]) for s in wf.steps())
    wf.check_depends_chain()
