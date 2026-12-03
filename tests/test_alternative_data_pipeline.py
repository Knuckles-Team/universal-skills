"""US-ALTERNATIVE-DATA-PIPELINE: the alternative-data discovery and quality-checked ingestion workflow."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _workflow_skill import Workflow  # noqa: E402


@pytest.fixture(scope="module")
def wf() -> Workflow:
    return Workflow("alternative-data-pipeline")


@pytest.mark.spec("US-ALTERNATIVE-DATA-PIPELINE-R001.1")
def test_step0_web_search(wf: Workflow) -> None:
    """Step 0 invokes web-search with the workflow inputs and yields the source packet."""
    wf.check_skill_step(0, "web-search", ["workflow inputs"], "alt_data_source_packet")
    assert "lookback window" in wf.numbered()[0]


@pytest.mark.spec("US-ALTERNATIVE-DATA-PIPELINE-R001.2")
def test_step1_web_crawler(wf: Workflow) -> None:
    """Step 1 invokes web-crawler on the source packet and yields raw documents."""
    wf.check_skill_step(
        1, "web-crawler", ["alt_data_source_packet"], "raw_alt_data_documents"
    )
    assert "non-empty body" in wf.numbered()[1]


@pytest.mark.spec("US-ALTERNATIVE-DATA-PIPELINE-R001.3")
def test_step2_data_ingest(wf: Workflow) -> None:
    """Step 2 invokes quant-data-ingest on the raw documents and yields the normalized dataset."""
    wf.check_skill_step(
        2, "quant-data-ingest", ["raw_alt_data_documents"], "normalized_alt_dataset"
    )
    assert "timestamps and instrument identifiers" in wf.numbered()[2]


@pytest.mark.spec("US-ALTERNATIVE-DATA-PIPELINE-R001.4")
def test_step3_quality_audit(wf: Workflow) -> None:
    """Step 3 invokes data-quality-auditor with the dataset and rule set and yields the report."""
    wf.check_skill_step(
        3,
        "data-quality-auditor",
        ["normalized_alt_dataset", "rule set"],
        "quality_report",
    )
    assert "pass or fail result for every rule" in wf.numbered()[3]
    assert [s.skill for s in wf.steps()] == [
        "web-search",
        "web-crawler",
        "quant-data-ingest",
        "data-quality-auditor",
    ]


@pytest.mark.spec("US-ALTERNATIVE-DATA-PIPELINE-R002")
def test_forbids_trades(wf: Workflow) -> None:
    """The output section forbids trades from this data alone."""
    wf.check_output_phrase("Do not place or recommend trades from this data alone")
    assert "normalized_alt_dataset" in wf.section("Output")
    assert "quality_report" in wf.section("Output")


@pytest.mark.spec("US-ALTERNATIVE-DATA-PIPELINE-R003.1")
def test_recovery_empty_sources(wf: Workflow) -> None:
    """An empty source packet is recovered by broadening and re-invoking web-search."""
    wf.check_recovery(
        "Source packet is empty",
        "Broaden",
        "lookback window",
        "re-invoke `$web-search`",
    )


@pytest.mark.spec("US-ALTERNATIVE-DATA-PIPELINE-R003.2")
def test_recovery_blank_pages(wf: Workflow) -> None:
    """Blank crawl pages are recovered by dropping the URL and substituting another source."""
    wf.check_recovery("blank pages", "Drop that URL", "substitute another source")


@pytest.mark.spec("US-ALTERNATIVE-DATA-PIPELINE-R003.3")
def test_recovery_ingest_reject(wf: Workflow) -> None:
    """Rejected records are recovered by fixing the field mapping and re-ingesting."""
    wf.check_recovery("Ingest rejects", "Fix the field mapping", "re-ingest")


@pytest.mark.spec("US-ALTERNATIVE-DATA-PIPELINE-R003.4")
def test_recovery_quality_fail(wf: Workflow) -> None:
    """Failed quality rules are recovered by removing duplicates or re-crawling, then re-auditing."""
    wf.check_recovery(
        "Quality report fails",
        "Remove duplicates",
        "re-crawl",
        "re-run `$data-quality-auditor`",
    )
    assert len(wf.recovery()) == 4


@pytest.mark.spec("US-ALTERNATIVE-DATA-PIPELINE-R004")
def test_declares_specialists_and_mode(wf: Workflow) -> None:
    """The frontmatter declares the workflow type, agent, sequential mode and four specialists."""
    wf.check_declares(
        "sequential",
        ["web-search", "web-crawler", "quant-data-ingest", "data-quality-auditor"],
    )
    wf.check_depends_chain()
