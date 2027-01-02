# US-BENCHMARK-TRACKING-ERROR requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_benchmark_tracking_error.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-BENCHMARK-TRACKING-ERROR-R001` | **The workflow invokes five steps with specialist agents in DAG order.** Rows: `US-BENCHMARK-TRACKING-ERROR-R001.1` to `.5`. Depends: US-BENCHMARK-TRACKING-ERROR-R001.1, US-BENCHMARK-TRACKING-ERROR-R001.2, US-BENCHMARK-TRACKING-ERROR-R001.3, US-BENCHMARK-TRACKING-ERROR-R001.4, US-BENCHMARK-TRACKING-ERROR-R001.5. | Every child row. |
| `US-BENCHMARK-TRACKING-ERROR-R001.1` | **Step 1: Benchmark Returns Collector.** Agent: data-fetcher. Tools: graph_query, sx_search. Verify that `benchmark-price-returns` has aligned daily dates. Depends: none. | `tests/test_benchmark_tracking_error.py::test_step1_returns` |
| `US-BENCHMARK-TRACKING-ERROR-R001.2` | **Step 2: Tracking Error Calculator.** Agent: compute-engine. Tools: graph_analyze. Verify that `rolling-tracking-errors` contains tracking error and active share values. Depends: none. | `tests/test_benchmark_tracking_error.py::test_step2_tracking_error` |
| `US-BENCHMARK-TRACKING-ERROR-R001.3` | **Step 3: Return Attribution Engine.** Agent: risk-assessor. Tools: graph_query, graph_analyze. Verify that `style-returns-attribution` splits asset selection from style effects. Depends: none. | `tests/test_benchmark_tracking_error.py::test_step3_attribution` |
| `US-BENCHMARK-TRACKING-ERROR-R001.4` | **Step 4: Drift Alert Dispatch.** Agent: report-generator. Tools: graph_write, document_tools. Verify that `portfolio-drift-verdicts` lists each bound checked. Depends: none. | `tests/test_benchmark_tracking_error.py::test_step4_alerts` |
| `US-BENCHMARK-TRACKING-ERROR-R001.5` | **Step 5: KG Persistence.** Agent: report-generator. Tools: graph_write. Verify that a graph_query for the new nodes returns the verdicts. Depends: none. | `tests/test_benchmark_tracking_error.py::test_step5_persist` |
| `US-BENCHMARK-TRACKING-ERROR-R002` | **The workflow declares parallel execution_mode and specialist agents with tool assignments.** Depends: none. | `tests/test_benchmark_tracking_error.py::test_declares_specialists_and_tools` |
| `US-BENCHMARK-TRACKING-ERROR-R003` | **The workflow has four concrete failure recovery cases.** Rows: `US-BENCHMARK-TRACKING-ERROR-R003.1` to `.4`. Depends: US-BENCHMARK-TRACKING-ERROR-R003.1, US-BENCHMARK-TRACKING-ERROR-R003.2, US-BENCHMARK-TRACKING-ERROR-R003.3, US-BENCHMARK-TRACKING-ERROR-R003.4. | Every child row. |
| `US-BENCHMARK-TRACKING-ERROR-R003.1` | **Recovery: return series misaligned.** Reindex both series to shared dates before Step 2. Depends: none. | `tests/test_benchmark_tracking_error.py::test_recovery_misaligned` |
| `US-BENCHMARK-TRACKING-ERROR-R003.2` | **Recovery: tracking error is NaN.** Shorten the window or extend the lookback and re-run Step 2. Depends: none. | `tests/test_benchmark_tracking_error.py::test_recovery_nan` |
| `US-BENCHMARK-TRACKING-ERROR-R003.3` | **Recovery: attribution does not sum.** Add missing style factor returns and re-run Step 3. Depends: none. | `tests/test_benchmark_tracking_error.py::test_recovery_attr_sum` |
| `US-BENCHMARK-TRACKING-ERROR-R003.4` | **Recovery: alerts not dispatched.** Confirm delivery tool available and write verdicts to report. Depends: none. | `tests/test_benchmark_tracking_error.py::test_recovery_alerts` |
