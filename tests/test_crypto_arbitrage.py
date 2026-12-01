"""US-CRYPTO-ARBITRAGE: parallel crypto arbitrage with pre-trade risk gate."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "crypto-arbitrage"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R001.1")
def test_step1_pair_scan(skill_text: str) -> None:
    """Step 1: CointegrationAnalyzer scans for pairs."""
    assert "cross_market_arb" in skill_text or "data-fetcher" in skill_text.lower()
    assert "cointegrat" in skill_text.lower()


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R001.2")
def test_step2_ou_estimate(skill_text: str) -> None:
    """Step 2: Ornstein-Uhlenbeck parameter estimation."""
    assert "compute-engine" in skill_text.lower() or "graph_analyze" in skill_text.lower()
    assert "mean-reversion" in skill_text.lower() or "reversion" in skill_text.lower()


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R001.3")
def test_step3_onchain(skill_text: str) -> None:
    """Step 3: On-chain analytics (whale alerts, funding, DEX)."""
    assert "risk-assessor" in skill_text.lower() or "crypto_connector" in skill_text
    assert "whale" in skill_text.lower() or "funding" in skill_text.lower()


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R001.4")
def test_step4_risk_check(skill_text: str) -> None:
    """Step 4: Pre-trade risk check gates order submission."""
    assert "emerald_risk_drawdown_check" in skill_text
    assert "pass" in skill_text.lower() or "explicit" in skill_text.lower()


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R001.5")
def test_step5_execute(skill_text: str) -> None:
    """Step 5: Submit paired orders only after risk passes."""
    assert "emerald_orders_submit" in skill_text
    assert "both legs" in skill_text.lower() or "order" in skill_text.lower()


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R001.6")
def test_step6_persist(skill_text: str) -> None:
    """Step 6: KG Persistence."""
    assert "graph_write" in skill_text
    assert "graph_query" in skill_text


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R002")
def test_risk_gate(skill_text: str) -> None:
    """The workflow enforces a pre-trade risk gate before order submission."""
    assert "pass" in skill_text.lower() and "before" in skill_text.lower()
    assert "order" in skill_text.lower() and "placed" in skill_text.lower()


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R003.1")
def test_recovery_risk_check(skill_text: str) -> None:
    """Recovery: do not submit, reduce size, re-run risk check."""
    assert "reduce" in skill_text.lower() or "position size" in skill_text.lower()


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R003.2")
def test_recovery_one_leg(skill_text: str) -> None:
    """Recovery: hedge filled leg, record unfilled leg."""
    assert "hedge" in skill_text.lower() or "leg" in skill_text.lower()


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R003.3")
def test_recovery_no_pairs(skill_text: str) -> None:
    """Recovery: extend lookback or add exchanges."""
    assert "lookback" in skill_text.lower() or "extend" in skill_text.lower()


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R003.4")
def test_recovery_rejected(skill_text: str) -> None:
    """Recovery: check credentials, resubmit with corrected size."""
    assert "credential" in skill_text.lower() or "resubmit" in skill_text.lower()


@pytest.mark.spec("US-CRYPTO-ARBITRAGE-R004")
def test_declares_specialists_and_tools(skill_text: str) -> None:
    """Frontmatter declares parallel execution_mode and tool assignments."""
    assert "skill_type: workflow" in skill_text
    assert "execution_mode: parallel" in skill_text
    assert "specialist_ids:" in skill_text
    assert "tool_assignments:" in skill_text or "graph_query" in skill_text
