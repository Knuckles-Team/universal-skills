# US-ALTERNATIVE-DATA-PIPELINE requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_alternative_data_pipeline.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-ALTERNATIVE-DATA-PIPELINE-R001` | **The workflow invokes four specialist skills in order.** Rows: `US-ALTERNATIVE-DATA-PIPELINE-R001.1` to `.4`. Depends: US-ALTERNATIVE-DATA-PIPELINE-R001.1, US-ALTERNATIVE-DATA-PIPELINE-R001.2, US-ALTERNATIVE-DATA-PIPELINE-R001.3, US-ALTERNATIVE-DATA-PIPELINE-R001.4. | Every child row. |
| `US-ALTERNATIVE-DATA-PIPELINE-R001.1` | **Step 0: web-search.** Invoke `$web-search` with workflow inputs. Verify that `alt_data_source_packet` lists source URLs within the lookback window. Depends: none. | `tests/test_alternative_data_pipeline.py::test_step0_web_search` |
| `US-ALTERNATIVE-DATA-PIPELINE-R001.2` | **Step 1: web-crawler.** Invoke `$web-crawler` with `alt_data_source_packet`. Verify that `raw_alt_data_documents` has a non-empty body for each URL. Depends: none. | `tests/test_alternative_data_pipeline.py::test_step1_web_crawler` |
| `US-ALTERNATIVE-DATA-PIPELINE-R001.3` | **Step 2: quant-data-ingest.** Invoke `$quant-data-ingest` with `raw_alt_data_documents`. Verify that `normalized_alt_dataset` carries timestamps and instrument identifiers. Depends: none. | `tests/test_alternative_data_pipeline.py::test_step2_data_ingest` |
| `US-ALTERNATIVE-DATA-PIPELINE-R001.4` | **Step 3: data-quality-auditor.** Invoke `$data-quality-auditor` with `normalized_alt_dataset` and the declared rule set. Verify that `quality_report` lists pass or fail for every rule. Depends: none. | `tests/test_alternative_data_pipeline.py::test_step3_quality_audit` |
| `US-ALTERNATIVE-DATA-PIPELINE-R002` | **The workflow forbids trades from alt-data.** The output section states "Do not place or recommend trades from this data alone". Depends: none. | `tests/test_alternative_data_pipeline.py::test_forbids_trades` |
| `US-ALTERNATIVE-DATA-PIPELINE-R003` | **The workflow has four failure recovery cases.** Rows: `US-ALTERNATIVE-DATA-PIPELINE-R003.1` to `.4`. Depends: US-ALTERNATIVE-DATA-PIPELINE-R003.1, US-ALTERNATIVE-DATA-PIPELINE-R003.2, US-ALTERNATIVE-DATA-PIPELINE-R003.3, US-ALTERNATIVE-DATA-PIPELINE-R003.4. | Every child row. |
| `US-ALTERNATIVE-DATA-PIPELINE-R003.1` | **Recovery: source packet is empty.** Broaden source categories or lookback window and re-invoke `$web-search`. Depends: none. | `tests/test_alternative_data_pipeline.py::test_recovery_empty_sources` |
| `US-ALTERNATIVE-DATA-PIPELINE-R003.2` | **Recovery: crawl returns blank pages.** Drop the URL and substitute another source from the search results. Depends: none. | `tests/test_alternative_data_pipeline.py::test_recovery_blank_pages` |
| `US-ALTERNATIVE-DATA-PIPELINE-R003.3` | **Recovery: ingest rejects records.** Fix the field mapping and re-ingest. Depends: none. | `tests/test_alternative_data_pipeline.py::test_recovery_ingest_reject` |
| `US-ALTERNATIVE-DATA-PIPELINE-R003.4` | **Recovery: quality report fails rules.** Remove duplicates or re-crawl and re-run `$data-quality-auditor`. Depends: none. | `tests/test_alternative_data_pipeline.py::test_recovery_quality_fail` |
| `US-ALTERNATIVE-DATA-PIPELINE-R004` | **The workflow declares specialist_ids and execution_mode.** Depends: none. | `tests/test_alternative_data_pipeline.py::test_declares_specialists_and_mode` |
