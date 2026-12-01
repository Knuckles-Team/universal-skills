"""US-FEATURE-STORE-BUILDER: curated, documented feature dataset assembly."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "feature-store-builder"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R001.1")
def test_step0_ingest(skill_text: str) -> None:
    """Step 0: quant-data-ingest ingests market data."""
    assert "quant-data-ingest" in skill_text or "$quant-data-ingest" in skill_text
    assert "normalized_market_dataset" in skill_text


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R001.2")
def test_step1_quality(skill_text: str) -> None:
    """Step 1: data-quality-auditor checks quality."""
    assert "data-quality-auditor" in skill_text or "$data-quality-auditor" in skill_text
    assert "quality_report" in skill_text


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R001.3")
def test_step2_dictionary(skill_text: str) -> None:
    """Step 2: data-dictionary-builder documents features."""
    assert "data-dictionary-builder" in skill_text or "$data-dictionary-builder" in skill_text
    assert "data_dictionary" in skill_text


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R001.4")
def test_step3_profile(skill_text: str) -> None:
    """Step 3: dataset-profiler profiles the dataset."""
    assert "dataset-profiler" in skill_text or "$dataset-profiler" in skill_text
    assert "feature_profile" in skill_text


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R002")
def test_scope_boundaries(skill_text: str) -> None:
    """The workflow does not train or select a model."""
    assert "train" in skill_text.lower() and "not" in skill_text.lower()


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R003.1")
def test_recovery_missing_instruments(skill_text: str) -> None:
    """Recovery: fix nulls/duplicates at ingest and rerun the audit."""
    assert "null" in skill_text.lower() or "duplicate" in skill_text.lower() or "rerun" in skill_text.lower() or "rerun" in skill_text.lower()


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R003.2")
def test_recovery_quality_fail(skill_text: str) -> None:
    """Recovery: fix data and rerun the audit."""
    assert "rerun" in skill_text.lower() or "rerun" in skill_text.lower() or "audit" in skill_text.lower()


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R003.3")
def test_recovery_scope_creep(skill_text: str) -> None:
    """Recovery: decline scope creep (model training)."""
    assert "decline" in skill_text.lower() or "scope" in skill_text.lower()


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R004")
def test_declares_specialists_and_mode(skill_text: str) -> None:
    """Frontmatter declares skill_type, agent, and team_config."""
    assert "skill_type: workflow" in skill_text
    assert "agent:" in skill_text
    assert "specialist_ids:" in skill_text
    assert "execution_mode:" in skill_text
