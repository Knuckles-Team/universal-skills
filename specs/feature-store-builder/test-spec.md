# US-FEATURE-STORE-BUILDER — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-FEATURE-STORE-BUILDER-R001` | Every child row. | See each child. |
| T-002 | `US-FEATURE-STORE-BUILDER-R001.1` | `tests/test_feature_store_builder.py::test_step0_ingest` | The skill invokes quant-data-ingest with universe and date range. The test verifies normalized_market_dataset output. |
| T-003 | `US-FEATURE-STORE-BUILDER-R001.2` | `tests/test_feature_store_builder.py::test_step1_quality` | The skill invokes data-quality-auditor with the rule set. The test verifies quality_report output. |
| T-004 | `US-FEATURE-STORE-BUILDER-R001.3` | `tests/test_feature_store_builder.py::test_step2_dictionary` | The skill invokes data-dictionary-builder with normalized_market_dataset. The test verifies feature_data_dictionary output. |
| T-005 | `US-FEATURE-STORE-BUILDER-R001.4` | `tests/test_feature_store_builder.py::test_step3_profile` | The skill invokes dataset-profiler with normalized_market_dataset. The test verifies feature_profile output. |
| T-006 | `US-FEATURE-STORE-BUILDER-R002` | `tests/test_feature_store_builder.py::test_scope_boundaries` | The skill output section states it does not train or select a model. |
| T-007 | `US-FEATURE-STORE-BUILDER-R003` | Every child row. | See each child. |
| T-008 | `US-FEATURE-STORE-BUILDER-R003.1` | `tests/test_feature_store_builder.py::test_recovery_nulls_duplicates` | The failure recovery table has a row for quality audit failure with concrete recovery (fix nulls/duplicates at ingest, rerun audit). |
| T-009 | `US-FEATURE-STORE-BUILDER-R003.2` | `tests/test_feature_store_builder.py::test_recovery_missing_fields` | The failure recovery table has a row for a dictionary that misses fields with concrete recovery (add the fields to the inputs, re-invoke data-dictionary-builder). |
| T-010 | `US-FEATURE-STORE-BUILDER-R003.3` | `tests/test_feature_store_builder.py::test_recovery_scope_creep` | The failure recovery table has a row for scope creep with concrete recovery (decline extra scope). |
| T-011 | `US-FEATURE-STORE-BUILDER-R004` | `tests/test_feature_store_builder.py::test_declares_specialists_and_mode` | The frontmatter has skill_type: workflow, agent, team_config with specialist_ids and execution_mode. |
