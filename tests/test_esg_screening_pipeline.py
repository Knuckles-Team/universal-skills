"""US-ESG-SCREENING-PIPELINE: public ESG disclosure gathering."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "esg-screening-pipeline"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R001.1")
def test_step0_web_search(skill_text: str) -> None:
    """Step 0: web-search locates ESG disclosures."""
    assert "web-search" in skill_text or "$web-search" in skill_text
    assert "esg_source_packet" in skill_text


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R001.2")
def test_step1_ingest(skill_text: str) -> None:
    """Step 1: quant-data-ingest normalizes ESG data."""
    assert "quant-data-ingest" in skill_text or "$quant-data-ingest" in skill_text
    assert "normalized_esg_dataset" in skill_text


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R001.3")
def test_step2_quality(skill_text: str) -> None:
    """Step 2: data-quality-auditor checks quality."""
    assert "data-quality-auditor" in skill_text or "$data-quality-auditor" in skill_text
    assert "quality_report" in skill_text


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R002")
def test_scope_boundaries(skill_text: str) -> None:
    """The workflow does not compute or assert a proprietary ESG score."""
    assert "esg score" not in skill_text.lower().split("## output")[1].lower() if "## output" in skill_text else "not compute" in skill_text.lower()


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R003.1")
def test_recovery_no_disclosure(skill_text: str) -> None:
    """Recovery: record gap and do not infer values."""
    assert "gap" in skill_text.lower() or "infer" in skill_text.lower()


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R003.2")
def test_recovery_quality_fail(skill_text: str) -> None:
    """Recovery: fix normalization and rerun audit."""
    assert "normalization" in skill_text.lower() or "rerun" in skill_text.lower() or "rerun" in skill_text.lower()


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R003.3")
def test_recovery_scope_creep(skill_text: str) -> None:
    """Recovery: decline scope creep (ESG score computation)."""
    assert "decline" in skill_text.lower() or "scope" in skill_text.lower()


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R004")
def test_declares_specialists_and_mode(skill_text: str) -> None:
    """Frontmatter declares skill_type, agent, and team_config."""
    assert "skill_type: workflow" in skill_text
    assert "agent:" in skill_text
    assert "specialist_ids:" in skill_text
    assert "execution_mode:" in skill_text
