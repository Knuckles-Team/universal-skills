# US-ALTERNATIVE-DATA-PIPELINE — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-ALTERNATIVE-DATA-PIPELINE-R001` | Every child row. | See each child. |
| T-002 | `US-ALTERNATIVE-DATA-PIPELINE-R001.1` | `tests/test_alternative_data_pipeline.py::test_step0_web_search` | The skill invokes `$web-search` with workflow inputs. The test verifies alt_data_source_packet output. |
| T-003 | `US-ALTERNATIVE-DATA-PIPELINE-R001.2` | `tests/test_alternative_data_pipeline.py::test_step1_web_crawler` | The skill invokes `$web-crawler` with alt_data_source_packet. The test verifies raw_alt_data_documents output. |
| T-004 | `US-ALTERNATIVE-DATA-PIPELINE-R001.3` | `tests/test_alternative_data_pipeline.py::test_step2_data_ingest` | The skill invokes `$quant-data-ingest` with raw_alt_data_documents. The test verifies normalized_alt_dataset output. |
| T-005 | `US-ALTERNATIVE-DATA-PIPELINE-R001.4` | `tests/test_alternative_data_pipeline.py::test_step3_quality_audit` | The skill invokes `$data-quality-auditor` with normalized_alt_dataset. The test verifies quality_report output. |
| T-006 | `US-ALTERNATIVE-DATA-PIPELINE-R002` | `tests/test_alternative_data_pipeline.py::test_forbids_trades` | The skill output section contains "Do not place or recommend trades from this data alone." |
| T-007 | `US-ALTERNATIVE-DATA-PIPELINE-R003` | Every child row. | See each child. |
| T-008 | `US-ALTERNATIVE-DATA-PIPELINE-R003.1` | `tests/test_alternative_data_pipeline.py::test_recovery_empty_sources` | The failure recovery table has a row for empty source packet with concrete recovery (broaden categories). |
| T-009 | `US-ALTERNATIVE-DATA-PIPELINE-R003.2` | `tests/test_alternative_data_pipeline.py::test_recovery_blank_pages` | The failure recovery table has a row for blank pages with concrete recovery (drop URL, substitute). |
| T-010 | `US-ALTERNATIVE-DATA-PIPELINE-R003.3` | `tests/test_alternative_data_pipeline.py::test_recovery_ingest_reject` | The failure recovery table has a row for ingest rejection with concrete recovery (fix field mapping). |
| T-011 | `US-ALTERNATIVE-DATA-PIPELINE-R003.4` | `tests/test_alternative_data_pipeline.py::test_recovery_quality_fail` | The failure recovery table has a row for quality failure with concrete recovery (remove duplicates, re-crawl). |
| T-012 | `US-ALTERNATIVE-DATA-PIPELINE-R004` | `tests/test_alternative_data_pipeline.py::test_declares_specialists_and_mode` | The frontmatter has skill_type: workflow, agent, team_config with specialist_ids and execution_mode. |
