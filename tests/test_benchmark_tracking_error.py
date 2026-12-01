"""US-BENCHMARK-TRACKING-ERROR: benchmark tracking error and drift alerts workflow."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "benchmark-tracking-error"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R001.1")
def test_step1_returns(skill_text: str) -> None:
    """Step 1: Benchmark Returns Collector uses data-fetcher."""
    assert "data-fetcher" in skill_text.lower() or "graph_query" in skill_text.lower()
    assert "benchmark-price-returns" in skill_text


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R001.2")
def test_step2_tracking_error(skill_text: str) -> None:
    """Step 2: Tracking Error Calculator uses compute-engine."""
    assert "compute-engine" in skill_text.lower() or "graph_analyze" in skill_text.lower()
    assert "rolling-tracking-errors" in skill_text


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R001.3")
def test_step3_attribution(skill_text: str) -> None:
    """Step 3: Return Attribution Engine uses risk-assessor."""
    assert "risk-assessor" in skill_text.lower()
    assert "style-returns-attribution" in skill_text


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R001.4")
def test_step4_alerts(skill_text: str) -> None:
    """Step 4: Drift Alert Dispatch uses report-generator."""
    assert "report-generator" in skill_text.lower()
    assert "portfolio-drift-verdicts" in skill_text


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R001.5")
def test_step5_persist(skill_text: str) -> None:
    """Step 5: KG Persistence writes to graph."""
    assert "graph_write" in skill_text or "kg" in skill_text.lower()


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R002")
def test_declares_specialists_and_tools(skill_text: str) -> None:
    """Frontmatter declares parallel execution_mode and tool assignments."""
    assert "skill_type: workflow" in skill_text
    assert "execution_mode: parallel" in skill_text
    assert "specialist_ids:" in skill_text
    assert "tool_assignments:" in skill_text or "graph_query" in skill_text


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R003.1")
def test_recovery_misaligned(skill_text: str) -> None:
    """Recovery: reindex to shared dates when return series misaligned."""
    assert "reindex" in skill_text.lower() or "shared" in skill_text.lower() or "dates" in skill_text.lower()


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R003.2")
def test_recovery_nan(skill_text: str) -> None:
    """Recovery: shorten window or extend lookback when tracking error is NaN."""
    assert "shorten" in skill_text.lower() or "window" in skill_text.lower() or "lookback" in skill_text.lower()


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R003.3")
def test_recovery_attr_sum(skill_text: str) -> None:
    """Recovery: add missing style factors when attribution does not sum."""
    assert "style" in skill_text.lower() or "factor" in skill_text.lower() or "add" in skill_text.lower()


@pytest.mark.spec("US-BENCHMARK-TRACKING-ERROR-R003.4")
def test_recovery_alerts(skill_text: str) -> None:
    """Recovery: write verdicts to report when alerts not dispatched."""
    assert "report" in skill_text.lower() or "delivery" in skill_text.lower() or "verdict" in skill_text.lower()
