# US-AUTOMATED-TEARSHEET requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_automated_tearsheet.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-AUTOMATED-TEARSHEET-R001` | **The workflow invokes three specialist skills in order.** Rows: `US-AUTOMATED-TEARSHEET-R001.1` to `.3`. | Every child row. |
| `US-AUTOMATED-TEARSHEET-R001.1` | **Step 0: quant-data-ingest.** Invoke `$quant-data-ingest` with universe and date range. Verify that `normalized_market_dataset` covers every instrument and the benchmark. | `tests/test_automated_tearsheet.py::test_step0_ingest` |
| `US-AUTOMATED-TEARSHEET-R001.2` | **Step 1: qlib-backtester.** Invoke `$qlib-backtester` with normalized_market_dataset and the strategy definition. Verify that `backtest_report` includes return, drawdown and benchmark-relative metrics. | `tests/test_automated_tearsheet.py::test_step1_backtest` |
| `US-AUTOMATED-TEARSHEET-R001.3` | **Step 2: document-converter.** Invoke `$document-converter` with backtest_report. Verify that `tearsheet_document` exists as Markdown or PDF and shows the same metrics as the report. | `tests/test_automated_tearsheet.py::test_step2_tearsheet` |
| `US-AUTOMATED-TEARSHEET-R002` | **The workflow forbids live trades.** The output section states "Do not place or recommend live trades". | `tests/test_automated_tearsheet.py::test_forbids_live_trades` |
| `US-AUTOMATED-TEARSHEET-R003` | **The workflow has three concrete failure recovery cases.** Rows: `US-AUTOMATED-TEARSHEET-R003.1` to `.3`. | Every child row. |
| `US-AUTOMATED-TEARSHEET-R003.1` | **Recovery: dataset misses instruments.** Correct the ticker list and re-run Step 0. | `tests/test_automated_tearsheet.py::test_recovery_missing_instruments` |
| `US-AUTOMATED-TEARSHEET-R003.2` | **Recovery: backtest errors on strategy.** Add required fields or fix the definition and re-run Step 1. | `tests/test_automated_tearsheet.py::test_recovery_backtest_error` |
| `US-AUTOMATED-TEARSHEET-R003.3` | **Recovery: tearsheet metrics differ.** Re-run `$document-converter` with Markdown output and compare. | `tests/test_automated_tearsheet.py::test_recovery_metrics_diff` |
| `US-AUTOMATED-TEARSHEET-R004` | **The workflow declares specialist_ids and execution_mode.** | `tests/test_automated_tearsheet.py::test_declares_specialists_and_mode` |
