# US-ESG-SCREENING-PIPELINE requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_esg_screening_pipeline.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-ESG-SCREENING-PIPELINE-R001` | **The workflow invokes three specialist skills in order.** Rows: `US-ESG-SCREENING-PIPELINE-R001.1` to `.3`. Depends: US-ESG-SCREENING-PIPELINE-R001.1, US-ESG-SCREENING-PIPELINE-R001.2, US-ESG-SCREENING-PIPELINE-R001.3. | Every child row. |
| `US-ESG-SCREENING-PIPELINE-R001.1` | **Step 0: web-search.** Invoke `$web-search` with company universe and categories. Verify that `esg_source_packet` has a source link for each company. Depends: none. | `tests/test_esg_screening_pipeline.py::test_step0_web_search` |
| `US-ESG-SCREENING-PIPELINE-R001.2` | **Step 1: quant-data-ingest.** Invoke `$quant-data-ingest` with `esg_source_packet`. Verify that `normalized_esg_dataset` is stored in Timeseries Memory. Depends: none. | `tests/test_esg_screening_pipeline.py::test_step1_ingest` |
| `US-ESG-SCREENING-PIPELINE-R001.3` | **Step 2: data-quality-auditor.** Invoke `$data-quality-auditor` with `normalized_esg_dataset`. Verify that `quality_report` lists pass or fail for each rule. Depends: none. | `tests/test_esg_screening_pipeline.py::test_step2_quality` |
| `US-ESG-SCREENING-PIPELINE-R002` | **The workflow enforces scope boundaries.** Does not compute or assert a proprietary ESG score. Depends: none. | `tests/test_esg_screening_pipeline.py::test_scope_boundaries` |
| `US-ESG-SCREENING-PIPELINE-R003` | **The workflow has three failure recovery cases.** Rows: `US-ESG-SCREENING-PIPELINE-R003.1` to `.3`. Depends: US-ESG-SCREENING-PIPELINE-R003.1, US-ESG-SCREENING-PIPELINE-R003.2, US-ESG-SCREENING-PIPELINE-R003.3. | Every child row. |
| `US-ESG-SCREENING-PIPELINE-R003.1` | **Recovery: company has no disclosure.** Record the gap in quality_report and do not infer values. Depends: none. | `tests/test_esg_screening_pipeline.py::test_recovery_no_disclosure` |
| `US-ESG-SCREENING-PIPELINE-R003.2` | **Recovery: quality report shows many failures.** Fix normalization in quant-data-ingest and rerun the audit. Depends: none. | `tests/test_esg_screening_pipeline.py::test_recovery_quality_fail` |
| `US-ESG-SCREENING-PIPELINE-R003.3` | **Recovery: scope creep (compute ESG score).** Decline, since the workflow outputs only the dataset and report. Depends: none. | `tests/test_esg_screening_pipeline.py::test_recovery_scope_creep` |
| `US-ESG-SCREENING-PIPELINE-R004` | **The workflow declares specialist_ids and execution_mode.** Depends: none. | `tests/test_esg_screening_pipeline.py::test_declares_specialists_and_mode` |
