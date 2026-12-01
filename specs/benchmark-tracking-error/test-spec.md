# US-BENCHMARK-TRACKING-ERROR — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-BENCHMARK-TRACKING-ERROR-R001` | Every child row. | See each child. |
| T-002 | `US-BENCHMARK-TRACKING-ERROR-R001.1` | `tests/test_benchmark_tracking_error.py::test_step1_returns` | The skill invokes data-fetcher with graph_query, sx_search. The test verifies benchmark-price-returns output. |
| T-003 | `US-BENCHMARK-TRACKING-ERROR-R001.2` | `tests/test_benchmark_tracking_error.py::test_step2_tracking_error` | The skill invokes compute-engine with graph_analyze. The test verifies rolling-tracking-errors output. |
| T-004 | `US-BENCHMARK-TRACKING-ERROR-R001.3` | `tests/test_benchmark_tracking_error.py::test_step3_attribution` | The skill invokes risk-assessor with graph_query, graph_analyze. The test verifies style-returns-attribution output. |
| T-005 | `US-BENCHMARK-TRACKING-ERROR-R001.4` | `tests/test_benchmark_tracking_error.py::test_step4_alerts` | The skill invokes report-generator with graph_write, document_tools. The test verifies portfolio-drift-verdicts output. |
| T-006 | `US-BENCHMARK-TRACKING-ERROR-R001.5` | `tests/test_benchmark_tracking_error.py::test_step5_persist` | The skill invokes report-generator with graph_write. The test verifies KG persistence of verdicts. |
| T-007 | `US-BENCHMARK-TRACKING-ERROR-R002` | `tests/test_benchmark_tracking_error.py::test_declares_specialists_and_tools` | The frontmatter has skill_type: workflow, parallel execution_mode, specialist_ids with tool_assignments. |
| T-008 | `US-BENCHMARK-TRACKING-ERROR-R003` | Every child row. | See each child. |
| T-009 | `US-BENCHMARK-TRACKING-ERROR-R003.1` | `tests/test_benchmark_tracking_error.py::test_recovery_misaligned` | The failure recovery table has a row for misaligned returns with concrete recovery (reindex to shared dates). |
| T-010 | `US-BENCHMARK-TRACKING-ERROR-R003.2` | `tests/test_benchmark_tracking_error.py::test_recovery_nan` | The failure recovery table has a row for NaN tracking error with concrete recovery (shorten window, re-run Step 2). |
| T-011 | `US-BENCHMARK-TRACKING-ERROR-R003.3` | `tests/test_benchmark_tracking_error.py::test_recovery_attr_sum` | The failure recovery table has a row for attribution not summing with concrete recovery (add style factors, re-run Step 3). |
| T-012 | `US-BENCHMARK-TRACKING-ERROR-R003.4` | `tests/test_benchmark_tracking_error.py::test_recovery_alerts` | The failure recovery table has a row for alerts not dispatched with concrete recovery (write to report). |
