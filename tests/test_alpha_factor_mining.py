"""US-ALPHA-FACTOR-MINING: parallel alpha factor mining and portfolio fusion."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "alpha-factor-mining"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R001.1")
def test_step1_technical(skill_text: str) -> None:
    """Step 1: Technical Alpha uses data-fetcher with graph_query, sx_search."""
    assert "data-fetcher" in skill_text.lower() or "graph_query" in skill_text.lower()
    assert "technical-factors" in skill_text
    assert "momentum" in skill_text.lower()


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R001.2")
def test_step2_fundamental(skill_text: str) -> None:
    """Step 2: Fundamental Alpha uses compute-engine with graph_analyze."""
    assert "compute-engine" in skill_text.lower() or "graph_analyze" in skill_text.lower()
    assert "fundamental-factors" in skill_text
    assert "pe" in skill_text.lower() or "debt-to-equity" in skill_text.lower()


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R001.3")
def test_step3_sentiment(skill_text: str) -> None:
    """Step 3: Sentiment Alpha uses risk-assessor."""
    assert "risk-assessor" in skill_text.lower()
    assert "sentiment-factors" in skill_text
    assert "sentiment" in skill_text.lower()


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R001.4")
def test_step4_fusion(skill_text: str) -> None:
    """Step 4: Factor Fusion uses report-generator with graph_write."""
    assert "report-generator" in skill_text.lower() or "graph_write" in skill_text.lower()
    assert "optimized-portfolio-weights" in skill_text
    assert "fused" in skill_text.lower() or "correlation" in skill_text.lower()


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R001.5")
def test_step5_persist(skill_text: str) -> None:
    """Step 5: KG Persistence writes to graph."""
    assert "graph_write" in skill_text
    assert "graph_query" in skill_text


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R002")
def test_declares_specialists_and_tools(skill_text: str) -> None:
    """Frontmatter declares parallel execution_mode and tool assignments."""
    assert "skill_type: workflow" in skill_text
    assert "execution_mode: parallel" in skill_text
    assert "specialist_ids:" in skill_text
    assert "tool_assignments:" in skill_text or "graph_query" in skill_text


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R003.1")
def test_recovery_empty_factor(skill_text: str) -> None:
    """Recovery: narrow universe when factor series is empty."""
    assert "narrow" in skill_text.lower() or "universe" in skill_text.lower()


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R003.2")
def test_recovery_collinearity(skill_text: str) -> None:
    """Recovery: drop weaker factor when fusion fails on collinearity."""
    assert "collinear" in skill_text.lower() or "drop" in skill_text.lower() or "weaker" in skill_text.lower()


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R003.3")
def test_recovery_infeasible(skill_text: str) -> None:
    """Recovery: relax risk budget when weights are infeasible."""
    assert "relax" in skill_text.lower() or "risk budget" in skill_text.lower()


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R003.4")
def test_recovery_kg_write(skill_text: str) -> None:
    """Recovery: add missing fields when KG write is rejected."""
    assert "missing" in skill_text.lower() or "graph_write" in skill_text


@pytest.mark.spec("US-ALPHA-FACTOR-MINING-R004")
def test_fuses_and_optimizes(skill_text: str) -> None:
    """The workflow fuses three factor sets and optimizes portfolio weights."""
    assert "fused" in skill_text.lower() or "fuse" in skill_text.lower()
    assert "optim" in skill_text.lower() or "mean-variance" in skill_text.lower()
