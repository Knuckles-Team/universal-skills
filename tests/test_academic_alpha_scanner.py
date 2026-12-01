"""US-ACADEMIC-ALPHA-SCANNER: the academic alpha screening workflow."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "academic-alpha-scanner"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R001.1")
def test_step0_scholarx(skill_text: str) -> None:
    """Step 0: scholarx-operations invokes with workflow inputs."""
    assert "$scholarx-operations" in skill_text
    assert "paper_source_packet" in skill_text


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R001.2")
def test_step1_citation_audit(skill_text: str) -> None:
    """Step 1: citation-auditor audits evidence."""
    assert "$citation-auditor" in skill_text
    assert "evidence_audit" in skill_text
    assert "supported" in skill_text.lower() or "unsupported" in skill_text.lower()


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R001.3")
def test_step2_factor_extraction(skill_text: str) -> None:
    """Step 2: factor-hypothesis-extractor extracts hypotheses."""
    assert "$factor-hypothesis-extractor" in skill_text
    assert "candidate_factor_hypotheses" in skill_text


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R001.4")
def test_step3_data_ingest(skill_text: str) -> None:
    """Step 3: quant-data-ingest obtains market data."""
    assert "$quant-data-ingest" in skill_text
    assert "normalized_market_dataset" in skill_text


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R001.5")
def test_step4_backtest(skill_text: str) -> None:
    """Step 4: qlib-backtester backtests candidates."""
    assert "$qlib-backtester" in skill_text
    assert "backtest_report" in skill_text


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R002")
def test_forbids_live_trades(skill_text: str) -> None:
    """The output section forbids live trades."""
    # Find the Output section
    output_match = skill_text.split("## Output")[1].split("## ")[0] if "## Output" in skill_text else ""
    assert "do not place" in output_match.lower() or "never place" in output_match.lower()


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R003.1")
def test_recovery_empty_papers(skill_text: str) -> None:
    """Recovery: widen date range when paper_source_packet is empty."""
    assert "paper_source_packet" in skill_text
    assert "widen" in skill_text.lower() or "date range" in skill_text.lower()


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R003.2")
def test_recovery_no_evidence(skill_text: str) -> None:
    """Recovery: drop unsupported papers from the packet."""
    assert "evidence_audit" in skill_text
    assert "drop" in skill_text.lower() or "unsupported" in skill_text.lower()


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R003.3")
def test_recovery_missing_instruments(skill_text: str) -> None:
    """Recovery: correct the ticker list and re-run Step 3."""
    assert "ticker" in skill_text.lower() or "correct" in skill_text.lower()


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R003.4")
def test_recovery_backtest_fail(skill_text: str) -> None:
    """Recovery: re-ingest with the correct frequency."""
    assert "frequency" in skill_text.lower() or "re-ingest" in skill_text.lower()


@pytest.mark.spec("US-ACADEMIC-ALPHA-SCANNER-R004")
def test_declares_specialists_and_mode(skill_text: str) -> None:
    """Frontmatter declares skill_type, agent, and team_config."""
    assert "skill_type: workflow" in skill_text
    assert "agent:" in skill_text
    assert "specialist_ids:" in skill_text
    assert "execution_mode:" in skill_text
