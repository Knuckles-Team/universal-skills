"""US-FREQTRADE-STRATEGY-DEPLOY: Freqtrade strategy scaffold, optimize, dry-run, live."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "freqtrade-strategy-deploy"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R001.1")
def test_step1_code(skill_text: str) -> None:
    """Step 1: Code the strategy with data-fetcher."""
    assert "data-fetcher" in skill_text.lower() or "graph_query" in skill_text.lower()
    assert "py_compile" in skill_text or "freqtrade-strategy-file" in skill_text


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R001.2")
def test_step2_hyperopt(skill_text: str) -> None:
    """Step 2: Tune parameters with freqtrade hyperopt."""
    assert "compute-engine" in skill_text.lower() or "hyperopt" in skill_text.lower()
    assert "optimized-hyperparameters" in skill_text


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R001.3")
def test_step3_dryrun(skill_text: str) -> None:
    """Step 3: Dry-run with risk-assessor."""
    assert "risk-assessor" in skill_text.lower() or "graph_analyze" in skill_text.lower()
    assert "dry-run-stability-metrics" in skill_text


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R001.4")
def test_step4_live(skill_text: str) -> None:
    """Step 4: Live deployment with report-generator."""
    assert "report-generator" in skill_text.lower() or "graph_write" in skill_text.lower()
    assert "live-deployment-logs" in skill_text
    assert "telegram" in skill_text.lower() or "webhook" in skill_text.lower()


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R001.5")
def test_step5_persist(skill_text: str) -> None:
    """Step 5: KG Persistence."""
    assert "graph_write" in skill_text
    assert "graph_query" in skill_text


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R002")
def test_dryrun_gate(skill_text: str) -> None:
    """The workflow enforces dry-run stability before live deployment."""
    assert "dry-run" in skill_text.lower()
    assert "pass" in skill_text.lower() or "before" in skill_text.lower() or "elevate" in skill_text.lower()


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R003.1")
def test_recovery_compile(skill_text: str) -> None:
    """Recovery: fix Python syntax and re-compile."""
    assert "compile" in skill_text.lower() or "syntax" in skill_text.lower() or "fix" in skill_text.lower()


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R003.2")
def test_recovery_hyperopt(skill_text: str) -> None:
    """Recovery: increase epochs or relax search space."""
    assert "epoch" in skill_text.lower() or "relax" in skill_text.lower() or "search space" in skill_text.lower()


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R003.3")
def test_recovery_dryrun(skill_text: str) -> None:
    """Recovery: fix strategy logic and re-run dry-run."""
    assert "logic" in skill_text.lower() or "re-run" in skill_text.lower() or "dry-run" in skill_text.lower()


@pytest.mark.spec("US-FREQTRADE-STRATEGY-DEPLOY-R004")
def test_declares_specialists_and_tools(skill_text: str) -> None:
    """Frontmatter declares parallel execution_mode and tool assignments."""
    assert "skill_type: workflow" in skill_text
    assert "execution_mode: parallel" in skill_text
    assert "specialist_ids:" in skill_text
    assert "tool_assignments:" in skill_text or "graph_query" in skill_text
