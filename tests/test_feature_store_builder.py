"""US-FEATURE-STORE-BUILDER: the curated, documented feature dataset assembly workflow."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _workflow_skill import Workflow  # noqa: E402


@pytest.fixture(scope="module")
def wf() -> Workflow:
    return Workflow("feature-store-builder")


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R001.1")
def test_step0_ingest(wf: Workflow) -> None:
    """Step 0 ingests raw market data for the universe and date range with the desired fields."""
    wf.check_skill_step(
        0, "quant-data-ingest", ["workflow inputs"], "normalized_market_dataset"
    )
    assert "universe and date range" in wf.numbered()[0]
    assert "desired feature fields" in wf.numbered()[0]


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R001.2")
def test_step1_quality(wf: Workflow) -> None:
    """Step 1 audits quality with the rule set and lists each rule result."""
    wf.check_skill_step(
        1,
        "data-quality-auditor",
        ["normalized_market_dataset", "rule set"],
        "quality_report",
    )
    assert "lists each rule result" in wf.numbered()[1]


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R001.3")
def test_step2_dictionary(wf: Workflow) -> None:
    """Step 2 documents each field in a feature data dictionary."""
    wf.check_skill_step(
        2,
        "data-dictionary-builder",
        ["normalized_market_dataset", "quality_report"],
        "feature_data_dictionary",
    )
    assert "entry for every field" in wf.numbered()[2]


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R001.4")
def test_step3_profile(wf: Workflow) -> None:
    """Step 3 profiles the dataset with row counts and summary statistics."""
    wf.check_skill_step(
        3, "dataset-profiler", ["normalized_market_dataset"], "feature_profile"
    )
    assert "row counts and summary statistics" in wf.numbered()[3]


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R002")
def test_scope_boundaries(wf: Workflow) -> None:
    """The output is the assembled feature store only; no model is trained or selected."""
    out = " ".join(wf.section("Output").split())
    for name in (
        "normalized_market_dataset",
        "feature_data_dictionary",
        "feature_profile",
    ):
        assert f"`{name}`" in out
    assert "Does not train or select a model" in out


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R003.1")
def test_recovery_nulls_duplicates(wf: Workflow) -> None:
    """A failed quality audit is recovered by fixing nulls and duplicates at ingest and re-auditing."""
    wf.check_recovery(
        "Quality audit fails",
        "Fix them at ingest via `$quant-data-ingest`",
        "rerun the audit",
    )
    assert "Nulls or duplicate rows" in wf.recovery()[0][1]


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R003.2")
def test_recovery_missing_fields(wf: Workflow) -> None:
    """A dictionary that misses fields is recovered by adding them to the inputs and re-invoking."""
    wf.check_recovery(
        "Dictionary misses fields",
        "Add the fields to the inputs",
        "re-invoke `$data-dictionary-builder`",
    )


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R003.3")
def test_recovery_scope_creep(wf: Workflow) -> None:
    """A request to train a model is declined because the workflow only assembles the store."""
    wf.check_recovery("train a model", "Decline", "only assembles the feature store")
    assert len(wf.recovery()) == 3


@pytest.mark.spec("US-FEATURE-STORE-BUILDER-R004")
def test_declares_specialists_and_mode(wf: Workflow) -> None:
    """The frontmatter declares the workflow type, agent, sequential mode and four specialists."""
    wf.check_declares(
        "sequential",
        [
            "quant-data-ingest",
            "data-quality-auditor",
            "data-dictionary-builder",
            "dataset-profiler",
        ],
    )
    wf.check_depends_chain()
