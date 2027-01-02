# US-DIVIDEND-REINVESTMENT requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_dividend_reinvestment.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-DIVIDEND-REINVESTMENT-R001` | **The workflow invokes five steps with specialist agents.** Rows: `US-DIVIDEND-REINVESTMENT-R001.1` to `.5`. Depends: US-DIVIDEND-REINVESTMENT-R001.1, US-DIVIDEND-REINVESTMENT-R001.2, US-DIVIDEND-REINVESTMENT-R001.3, US-DIVIDEND-REINVESTMENT-R001.4, US-DIVIDEND-REINVESTMENT-R001.5. | Every child row. |
| `US-DIVIDEND-REINVESTMENT-R001.1` | **Step 1: Dividend Payment Auditor.** Agent: data-fetcher. Tools: graph_query, sx_search. Verify that dividend-ledger-receipts lists at least one cash dividend payout with an amount and date. Depends: none. | `tests/test_dividend_reinvestment.py::test_step1_auditor` |
| `US-DIVIDEND-REINVESTMENT-R001.2` | **Step 2: Target Allocation Solver.** Agent: compute-engine. Tools: graph_analyze. Verify that reinvestment-weight-adjustments names each under-allocated holding. Depends: none. | `tests/test_dividend_reinvestment.py::test_step2_solver` |
| `US-DIVIDEND-REINVESTMENT-R001.3` | **Step 3: Order Lot Sizing.** Agent: risk-assessor. Tools: graph_query, graph_analyze. Verify that total cost in sized-dividend-orders does not exceed the dividend cash balance. Depends: none. | `tests/test_dividend_reinvestment.py::test_step3_sizing` |
| `US-DIVIDEND-REINVESTMENT-R001.4` | **Step 4: Reinvest Order Runner.** Agent: report-generator. Tools: graph_write, document_tools. Verify that dividend-reinvestment-logs records each order with updated lot holdings. Depends: none. | `tests/test_dividend_reinvestment.py::test_step4_runner` |
| `US-DIVIDEND-REINVESTMENT-R001.5` | **Step 5: KG Persistence.** Agent: report-generator. Tools: graph_write. Verify that graph_query returns the new reinvestment records. Depends: none. | `tests/test_dividend_reinvestment.py::test_step5_persist` |
| `US-DIVIDEND-REINVESTMENT-R002` | **The workflow enforces dividend-balance safety.** Total cost ≤ dividend cash balance. Depends: none. | `tests/test_dividend_reinvestment.py::test_balance_safety` |
| `US-DIVIDEND-REINVESTMENT-R003` | **The workflow has at least three failure recovery cases.** Rows: `US-DIVIDEND-REINVESTMENT-R003.1` to `.3`. Depends: US-DIVIDEND-REINVESTMENT-R003.1, US-DIVIDEND-REINVESTMENT-R003.2, US-DIVIDEND-REINVESTMENT-R003.3. | Every child row. |
| `US-DIVIDEND-REINVESTMENT-R003.1` | **Recovery: empty dividend receipts.** Widen the dividend date range and re-invoke the auditor. Depends: none. | `tests/test_dividend_reinvestment.py::test_recovery_empty_receipts` |
| `US-DIVIDEND-REINVESTMENT-R003.2` | **Recovery: solver fails.** Adjust target weights or use fallback allocation and re-run Step 2. Depends: none. | `tests/test_dividend_reinvestment.py::test_recovery_solver_fail` |
| `US-DIVIDEND-REINVESTMENT-R003.3` | **Recovery: order execution fails.** Retry with a corrected size or switch to a limit order, for the failed lots only. Depends: none. | `tests/test_dividend_reinvestment.py::test_recovery_order_fail` |
| `US-DIVIDEND-REINVESTMENT-R004` | **The workflow declares parallel execution_mode and four specialist agents with tool assignments.** Depends: none. | `tests/test_dividend_reinvestment.py::test_declares_specialists_and_tools` |
