# US-ESG-SCREENING-PIPELINE — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-ESG-SCREENING-PIPELINE-R001` | Every child row. | See each child. |
| T-002 | `US-ESG-SCREENING-PIPELINE-R001.1` | `tests/test_esg_screening_pipeline.py::test_step0_web_search` | The skill invokes web-search with company universe. The test verifies esg_source_packet output. |
| T-003 | `US-ESG-SCREENING-PIPELINE-R001.2` | `tests/test_esg_screening_pipeline.py::test_step1_ingest` | The skill invokes quant-data-ingest with esg_source_packet. The test verifies normalized_esg_dataset. |
| T-004 | `US-ESG-SCREENING-PIPELINE-R001.3` | `tests/test_esg_screening_pipeline.py::test_step2_quality` | The skill invokes data-quality-auditor with normalized_esg_dataset. The test verifies quality_report output. |
| T-005 | `US-ESG-SCREENING-PIPELINE-R002` | `tests/test_esg_screening_pipeline.py::test_scope_boundaries` | The skill output section contains "Does not compute or assert a proprietary ESG score." |
| T-006 | `US-ESG-SCREENING-PIPELINE-R003` | Every child row. | See each child. |
| T-007 | `US-ESG-SCREENING-PIPELINE-R003.1` | `tests/test_esg_screening_pipeline.py::test_recovery_no_disclosure` | The failure recovery table has a row for no disclosure with concrete recovery (record gap, do not infer). |
| T-008 | `US-ESG-SCREENING-PIPELINE-R003.2` | `tests/test_esg_screening_pipeline.py::test_recovery_quality_fail` | The failure recovery table has a row for many failures with concrete recovery (fix normalization, rerun audit). |
| T-009 | `US-ESG-SCREENING-PIPELINE-R003.3` | `tests/test_esg_screening_pipeline.py::test_recovery_scope_creep` | The failure recovery table has a row for scope creep with concrete recovery (decline extra scope). |
| T-010 | `US-ESG-SCREENING-PIPELINE-R004` | `tests/test_esg_screening_pipeline.py::test_declares_specialists_and_mode` | The frontmatter has skill_type: workflow, agent, team_config with specialist_ids and execution_mode. |
