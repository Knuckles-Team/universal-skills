# US-FEATURE-STORE-BUILDER requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_feature_store_builder.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-FEATURE-STORE-BUILDER-R001` | **The workflow invokes four specialist skills in order.** Rows: `US-FEATURE-STORE-BUILDER-R001.1` to `.4`. Depends: US-FEATURE-STORE-BUILDER-R001.1, US-FEATURE-STORE-BUILDER-R001.2, US-FEATURE-STORE-BUILDER-R001.3, US-FEATURE-STORE-BUILDER-R001.4. | Every child row. |
| `US-FEATURE-STORE-BUILDER-R001.1` | **Step 0: quant-data-ingest.** Invoke `$quant-data-ingest` with universe and date range. Verify that `normalized_market_dataset` covers the desired feature fields. Depends: none. | `tests/test_feature_store_builder.py::test_step0_ingest` |
| `US-FEATURE-STORE-BUILDER-R001.2` | **Step 1: data-quality-auditor.** Invoke `$data-quality-auditor` with the rule set. Verify that `quality_report` lists each rule result. Depends: none. | `tests/test_feature_store_builder.py::test_step1_quality` |
| `US-FEATURE-STORE-BUILDER-R001.3` | **Step 2: data-dictionary-builder.** Invoke `$data-dictionary-builder` with normalized_market_dataset. Verify that `feature_data_dictionary` has an entry for every field. Depends: none. | `tests/test_feature_store_builder.py::test_step2_dictionary` |
| `US-FEATURE-STORE-BUILDER-R001.4` | **Step 3: dataset-profiler.** Invoke `$dataset-profiler` with normalized_market_dataset. Verify that `feature_profile` includes row counts and summary statistics. Depends: none. | `tests/test_feature_store_builder.py::test_step3_profile` |
| `US-FEATURE-STORE-BUILDER-R002` | **The workflow enforces no model training.** Only prepares documented data. Depends: none. | `tests/test_feature_store_builder.py::test_scope_boundaries` |
| `US-FEATURE-STORE-BUILDER-R003` | **The workflow has three failure recovery cases.** Rows: `US-FEATURE-STORE-BUILDER-R003.1` to `.3`. Depends: US-FEATURE-STORE-BUILDER-R003.1, US-FEATURE-STORE-BUILDER-R003.2, US-FEATURE-STORE-BUILDER-R003.3. | Every child row. |
| `US-FEATURE-STORE-BUILDER-R003.1` | **Recovery: quality audit fails (nulls or duplicates).** Fix them at ingest via quant-data-ingest and rerun the audit. Depends: none. | `tests/test_feature_store_builder.py::test_recovery_nulls_duplicates` |
| `US-FEATURE-STORE-BUILDER-R003.2` | **Recovery: dictionary misses fields.** Add the fields to the inputs and re-invoke data-dictionary-builder. Depends: none. | `tests/test_feature_store_builder.py::test_recovery_missing_fields` |
| `US-FEATURE-STORE-BUILDER-R003.3` | **Recovery: scope creep (train model).** Decline the extra scope. Depends: none. | `tests/test_feature_store_builder.py::test_recovery_scope_creep` |
| `US-FEATURE-STORE-BUILDER-R004` | **The workflow declares specialist_ids and execution_mode.** Depends: none. | `tests/test_feature_store_builder.py::test_declares_specialists_and_mode` |
