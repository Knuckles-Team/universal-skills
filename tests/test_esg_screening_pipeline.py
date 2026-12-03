"""US-ESG-SCREENING-PIPELINE: the public ESG disclosure gathering and validated normalization workflow."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _workflow_skill import Workflow  # noqa: E402


@pytest.fixture(scope="module")
def wf() -> Workflow:
    return Workflow("esg-screening-pipeline")


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R001.1")
def test_step0_web_search(wf: Workflow) -> None:
    """Step 0 searches for disclosures given the company universe and categories."""
    wf.check_skill_step(0, "web-search", ["workflow inputs"], "esg_source_packet")
    assert "company universe and categories" in wf.numbered()[0]
    assert "source link for each company" in wf.numbered()[0]


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R001.2")
def test_step1_ingest(wf: Workflow) -> None:
    """Step 1 normalizes the source packet into Timeseries Memory."""
    wf.check_skill_step(
        1, "quant-data-ingest", ["esg_source_packet"], "normalized_esg_dataset"
    )
    assert "Timeseries Memory" in wf.numbered()[1]


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R001.3")
def test_step2_quality(wf: Workflow) -> None:
    """Step 2 audits the dataset against the rule set and lists pass or fail per rule."""
    wf.check_skill_step(
        2,
        "data-quality-auditor",
        ["normalized_esg_dataset", "rule set"],
        "quality_report",
    )
    assert "pass or fail for each rule" in wf.numbered()[2]


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R002")
def test_scope_boundaries(wf: Workflow) -> None:
    """The output is the dataset and report only; no proprietary ESG score is computed or asserted."""
    out = " ".join(wf.section("Output").split())
    assert "`normalized_esg_dataset` and `quality_report`" in out
    assert "Does not compute or assert a proprietary ESG score" in out


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R003.1")
def test_recovery_no_disclosure(wf: Workflow) -> None:
    """A company without disclosure is recorded as a gap in the report and never inferred."""
    wf.check_recovery(
        "no disclosure", "Record the gap in `quality_report`", "do not infer values"
    )


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R003.2")
def test_recovery_quality_fail(wf: Workflow) -> None:
    """Many rule failures are recovered by fixing the normalization and rerunning the audit."""
    wf.check_recovery(
        "rule failures",
        "Fix the normalization in `$quant-data-ingest`",
        "rerun the audit",
    )


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R003.3")
def test_recovery_scope_creep(wf: Workflow) -> None:
    """A request to compute an ESG score is declined; only the dataset and report are output."""
    wf.check_recovery("compute an ESG score", "Decline", "only the dataset and report")
    assert len(wf.recovery()) == 3


@pytest.mark.spec("US-ESG-SCREENING-PIPELINE-R004")
def test_declares_specialists_and_mode(wf: Workflow) -> None:
    """The frontmatter declares the workflow type, agent, sequential mode and three specialists."""
    wf.check_declares(
        "sequential", ["web-search", "quant-data-ingest", "data-quality-auditor"]
    )
    wf.check_depends_chain()
