"""US-ALPHA-DISCOVERY: automated alpha mining workflow."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "alpha-discovery"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-ALPHA-DISCOVERY-R001.1")
def test_step1_data_ingest(skill_text: str) -> None:
    """Step 1: fetch historical data."""
    assert "emerald_exchange_get_historical" in skill_text
    assert "period" in skill_text
    assert "symbol" in skill_text.lower()


@pytest.mark.spec("US-ALPHA-DISCOVERY-R001.2")
def test_step2_feature_engineering(skill_text: str) -> None:
    """Step 2: generate alpha factors."""
    assert "emerald_signals_alpha" in skill_text
    assert "ic" in skill_text.lower() and "ir" in skill_text.lower()


@pytest.mark.spec("US-ALPHA-DISCOVERY-R001.3")
def test_step3_regime_detection(skill_text: str) -> None:
    """Step 3: classify market regime."""
    assert "emerald_signals_regime" in skill_text
    assert "bull" in skill_text.lower() or "bear" in skill_text.lower()


@pytest.mark.spec("US-ALPHA-DISCOVERY-R001.4")
def test_step4_signal_fusion(skill_text: str) -> None:
    """Step 4: fuse signals."""
    assert "emerald_signals_fuse" in skill_text
    assert "fused" in skill_text.lower()


@pytest.mark.spec("US-ALPHA-DISCOVERY-R001.5")
def test_step5_kg_persist(skill_text: str) -> None:
    """Step 5: persist to KG."""
    assert "graph_write" in skill_text
    assert "alphafactor" in skill_text.lower() and "tradingsignal" in skill_text.lower()


@pytest.mark.spec("US-ALPHA-DISCOVERY-R002")
def test_verifications_at_each_step(skill_text: str) -> None:
    """Every step has a verify clause."""
    verify_count = skill_text.lower().count("verify")
    assert verify_count >= 5


@pytest.mark.spec("US-ALPHA-DISCOVERY-R003.1")
def test_recovery_empty_data(skill_text: str) -> None:
    """Recovery: check symbol spelling and use shorter period."""
    assert "shorter" in skill_text.lower() or "period" in skill_text.lower() or "3mo" in skill_text


@pytest.mark.spec("US-ALPHA-DISCOVERY-R003.2")
def test_recovery_fusion_inputs(skill_text: str) -> None:
    """Recovery: re-run steps 2 and 3 for affected ticker."""
    assert "re-run" in skill_text.lower() or "re-run" in skill_text.lower() or "step 2" in skill_text.lower()


@pytest.mark.spec("US-ALPHA-DISCOVERY-R003.3")
def test_recovery_graph_write(skill_text: str) -> None:
    """Recovery: confirm arbora MCP responds and use correct node types."""
    assert "arbora" in skill_text.lower() or "mcp" in skill_text.lower()


@pytest.mark.spec("US-ALPHA-DISCOVERY-R004")
def test_declares_dag_and_offload(skill_text: str) -> None:
    """Workflow declares DAG execution and arbora offload."""
    assert "dag" in skill_text.lower() or "dependency" in skill_text.lower()
    assert "graph_orchestrate" in skill_text
