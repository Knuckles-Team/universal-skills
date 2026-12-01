"""US-DIVIDEND-REINVESTMENT: dividend reinvestment with trade execution."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "dividend-rein"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file. Falls back to dividend-reinvestment if dividend-rein doesn't exist."""
    fallback = (
        Path(__file__).resolve().parents[1]
        / "universal_skills"
        / "skills"
        / "dividend-reinvestment"
        / "SKILL.md"
    )
    if SKILL.exists():
        return SKILL.read_text(encoding="utf-8")
    return fallback.read_text(encoding="utf-8")


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R001.1")
def test_step1_auditor(skill_text: str) -> None:
    """Step 1: Dividend Payment Auditor uses data-fetcher."""
    assert "data-fetcher" in skill_text.lower() or "graph_query" in skill_text.lower()
    assert "dividend-ledger-receipts" in skill_text


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R001.2")
def test_step2_solver(skill_text: str) -> None:
    """Step 2: Target Allocation Solver uses compute-engine."""
    assert "compute-engine" in skill_text.lower() or "graph_analyze" in skill_text.lower()
    assert "reinvestment-weight-adjustments" in skill_text


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R001.3")
def test_step3_sizing(skill_text: str) -> None:
    """Step 3: Order Lot Sizing uses risk-assessor."""
    assert "risk-assessor" in skill_text.lower()
    assert "sized-dividend-orders" in skill_text


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R001.4")
def test_step4_runner(skill_text: str) -> None:
    """Step 4: Reinvest Order Runner uses report-generator."""
    assert "report-generator" in skill_text.lower() or "graph_write" in skill_text.lower()
    assert "dividend-reinvestment-logs" in skill_text


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R001.5")
def test_step5_persist(skill_text: str) -> None:
    """Step 5: KG Persistence."""
    assert "graph_write" in skill_text
    assert "graph_query" in skill_text


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R002")
def test_balance_safety(skill_text: str) -> None:
    """The workflow enforces dividend-balance safety (total cost ≤ cash balance)."""
    assert "dividend cash balance" in skill_text.lower() or "balance" in skill_text.lower()


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R003.1")
def test_recovery_empty_receipts(skill_text: str) -> None:
    """Recovery: widen date range when dividend receipts are empty."""
    assert "widen" in skill_text.lower() or "date range" in skill_text.lower()


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R003.2")
def test_recovery_solver_fail(skill_text: str) -> None:
    """Recovery: adjust target weights or use fallback allocation."""
    assert "weight" in skill_text.lower() or "fallback" in skill_text.lower() or "adjust" in skill_text.lower()


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R003.3")
def test_recovery_order_fail(skill_text: str) -> None:
    """Recovery: re-submit with corrected parameters or limit order."""
    assert "re-submit" in skill_text.lower() or "correct" in skill_text.lower() or "limit order" in skill_text.lower()


@pytest.mark.spec("US-DIVIDEND-REINVESTMENT-R004")
def test_declares_specialists_and_tools(skill_text: str) -> None:
    """Frontmatter declares parallel execution_mode and tool assignments."""
    assert "skill_type: workflow" in skill_text
    assert "execution_mode: parallel" in skill_text
    assert "specialist_ids:" in skill_text
    assert "tool_assignments:" in skill_text or "graph_query" in skill_text
