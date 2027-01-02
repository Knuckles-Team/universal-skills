# US-FACTOR-EXPOSURE-MONITOR requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_factor_exposure_monitor.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-FACTOR-EXPOSURE-MONITOR-R001` | **The workflow invokes two specialist skills in order.** Rows: `US-FACTOR-EXPOSURE-MONITOR-R001.1` to `.2`. Depends: US-FACTOR-EXPOSURE-MONITOR-R001.1, US-FACTOR-EXPOSURE-MONITOR-R001.2. | Every child row. |
| `US-FACTOR-EXPOSURE-MONITOR-R001.1` | **Step 0: quant-data-ingest.** Invoke `$quant-data-ingest` for the portfolio universe. Verify that `normalized_market_dataset` covers the requested date range. Depends: none. | `tests/test_factor_exposure_monitor.py::test_step0_ingest` |
| `US-FACTOR-EXPOSURE-MONITOR-R001.2` | **Step 1: qlib-backtester.** Invoke `$qlib-backtester` with normalized_market_dataset and the factor set. Verify that `factor_exposure_report` contains a loading for each supplied factor. Depends: none. | `tests/test_factor_exposure_monitor.py::test_step1_exposure` |
| `US-FACTOR-EXPOSURE-MONITOR-R002` | **The workflow enforces no factor discovery.** Only measures already-defined factors. Does not place trades. Depends: none. | `tests/test_factor_exposure_monitor.py::test_scope_boundaries` |
| `US-FACTOR-EXPOSURE-MONITOR-R003` | **The workflow has three failure recovery cases.** Rows: `US-FACTOR-EXPOSURE-MONITOR-R003.1` to `.3`. Depends: US-FACTOR-EXPOSURE-MONITOR-R003.1, US-FACTOR-EXPOSURE-MONITOR-R003.2, US-FACTOR-EXPOSURE-MONITOR-R003.3. | Every child row. |
| `US-FACTOR-EXPOSURE-MONITOR-R003.1` | **Recovery: dataset misses instruments.** Correct the ticker list and re-run Step 0. Depends: none. | `tests/test_factor_exposure_monitor.py::test_recovery_missing_instruments` |
| `US-FACTOR-EXPOSURE-MONITOR-R003.2` | **Recovery: backtest fails on factor set.** Verify factor definitions are valid and re-run Step 1. Depends: none. | `tests/test_factor_exposure_monitor.py::test_recovery_backtest_fail` |
| `US-FACTOR-EXPOSURE-MONITOR-R003.3` | **Recovery: scope creep (discover factors).** Decline the extra scope. Depends: none. | `tests/test_factor_exposure_monitor.py::test_recovery_scope_creep` |
| `US-FACTOR-EXPOSURE-MONITOR-R004` | **The workflow declares specialist_ids and execution_mode.** Depends: none. | `tests/test_factor_exposure_monitor.py::test_declares_specialists_and_mode` |
