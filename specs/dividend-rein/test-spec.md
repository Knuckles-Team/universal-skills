# US-DIVIDEND-REINVESTMENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-DIVIDEND-REINVESTMENT-R001` | Every child row. | See each child. |
| T-002 | `US-DIVIDEND-REINVESTMENT-R001.1` | `tests/test_dividend_reinvestment.py::test_step1_auditor` | The skill invokes data-fetcher with graph_query, sx_search. The test verifies dividend-ledger-receipts output. |
| T-003 | `US-DIVIDEND-REINVESTMENT-R001.2` | `tests/test_dividend_reinvestment.py::test_step2_solver` | The skill invokes compute-engine with graph_analyze. The test verifies reinvestment-weight-adjustments output. |
| T-004 | `US-DIVIDEND-REINVESTMENT-R001.3` | `tests/test_dividend_reinvestment.py::test_step3_sizing` | The skill invokes risk-assessor with graph_query, graph_analyze. The test verifies sized-dividend-orders output. |
| T-005 | `US-DIVIDEND-REINVESTMENT-R001.4` | `tests/test_dividend_reinvestment.py::test_step4_runner` | The skill invokes report-generator with graph_write, document_tools. The test verifies dividend-reinvestment-logs output. |
| T-006 | `US-DIVIDEND-REINVESTMENT-R001.5` | `tests/test_dividend_reinvestment.py::test_step5_persist` | The skill invokes graph_write for KG persistence. The test verifies graph_query returns reinvestment records. |
| T-007 | `US-DIVIDEND-REINVESTMENT-R002` | `tests/test_dividend_reinvestment.py::test_balance_safety` | The skill text states total cost in sized-dividend-orders does not exceed dividend cash balance. |
| T-008 | `US-DIVIDEND-REINVESTMENT-R003` | Every child row. | See each child. |
| T-009 | `US-DIVIDEND-REINVESTMENT-R003.1` | `tests/test_dividend_reinvestment.py::test_recovery_empty_receipts` | The failure recovery table has a row for empty receipts with concrete recovery (widen date range). |
| T-010 | `US-DIVIDEND-REINVESTMENT-R003.2` | `tests/test_dividend_reinvestment.py::test_recovery_solver_fail` | The failure recovery table has a row for solver failure with concrete recovery (adjust weights, fallback). |
| T-011 | `US-DIVIDEND-REINVESTMENT-R003.3` | `tests/test_dividend_reinvestment.py::test_recovery_order_fail` | The failure recovery table has a row for order failure with concrete recovery (retry, limit order). |
| T-012 | `US-DIVIDEND-REINVESTMENT-R004` | `tests/test_dividend_reinvestment.py::test_declares_specialists_and_tools` | The frontmatter has skill_type: workflow, parallel execution_mode, specialist_ids with tool_assignments. |
