# US-EARNINGS-CALENDAR-PIPELINE requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_earnings_calendar_pipeline.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-EARNINGS-CALENDAR-PIPELINE-R001` | **The workflow invokes two specialist skills in order.** Rows: `US-EARNINGS-CALENDAR-PIPELINE-R001.1` to `.2`. Depends: US-EARNINGS-CALENDAR-PIPELINE-R001.1, US-EARNINGS-CALENDAR-PIPELINE-R001.2. | Every child row. |
| `US-EARNINGS-CALENDAR-PIPELINE-R001.1` | **Step 0: web-search.** Invoke `$web-search` with ticker universe and lookahead. Verify that `earnings_date_source_packet` has a source URL and a date for each ticker. Depends: none. | `tests/test_earnings_calendar_pipeline.py::test_step0_web_search` |
| `US-EARNINGS-CALENDAR-PIPELINE-R001.2` | **Step 1: quant-data-ingest.** Invoke `$quant-data-ingest` with `earnings_date_source_packet`. Verify that `normalized_earnings_calendar` is stored in Timeseries Memory. Depends: none. | `tests/test_earnings_calendar_pipeline.py::test_step1_ingest` |
| `US-EARNINGS-CALENDAR-PIPELINE-R002` | **The workflow enforces scope boundaries.** Output only normalized_earnings_calendar. Does not forecast surprises or trade. Depends: none. | `tests/test_earnings_calendar_pipeline.py::test_scope_boundaries` |
| `US-EARNINGS-CALENDAR-PIPELINE-R003` | **The workflow has three failure recovery cases.** Rows: `US-EARNINGS-CALENDAR-PIPELINE-R003.1` to `.3`. Depends: US-EARNINGS-CALENDAR-PIPELINE-R003.1, US-EARNINGS-CALENDAR-PIPELINE-R003.2, US-EARNINGS-CALENDAR-PIPELINE-R003.3. | Every child row. |
| `US-EARNINGS-CALENDAR-PIPELINE-R003.1` | **Recovery: ticker has no date.** Widen the lookahead or search investor-relations page via web-search. Depends: none. | `tests/test_earnings_calendar_pipeline.py::test_recovery_no_date` |
| `US-EARNINGS-CALENDAR-PIPELINE-R003.2` | **Recovery: dates in mixed formats.** Normalize dates to ISO 8601 and re-invoke quant-data-ingest. Depends: none. | `tests/test_earnings_calendar_pipeline.py::test_recovery_mixed_dates` |
| `US-EARNINGS-CALENDAR-PIPELINE-R003.3` | **Recovery: scope creep (forecast).** Decline the extra scope. Depends: none. | `tests/test_earnings_calendar_pipeline.py::test_recovery_scope_creep` |
| `US-EARNINGS-CALENDAR-PIPELINE-R004` | **The workflow declares specialist_ids and execution_mode.** Depends: none. | `tests/test_earnings_calendar_pipeline.py::test_declares_specialists_and_mode` |
