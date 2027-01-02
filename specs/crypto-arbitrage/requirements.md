# US-CRYPTO-ARBITRAGE requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_crypto_arbitrage.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-CRYPTO-ARBITRAGE-R001` | **The workflow invokes six steps with specialist agents.** Rows: `US-CRYPTO-ARBITRAGE-R001.1` to `.6`. Depends: US-CRYPTO-ARBITRAGE-R001.1, US-CRYPTO-ARBITRAGE-R001.2, US-CRYPTO-ARBITRAGE-R001.3, US-CRYPTO-ARBITRAGE-R001.4, US-CRYPTO-ARBITRAGE-R001.5, US-CRYPTO-ARBITRAGE-R001.6. | Every child row. |
| `US-CRYPTO-ARBITRAGE-R001.1` | **Step 1: Pair Scan.** Agent: data-fetcher. Tools: graph_query, sx_search. Tool: cross_market_arb.py CointegrationAnalyzer. Verify that the output lists at least one pair with a cointegration statistic. Depends: none. | `tests/test_crypto_arbitrage.py::test_step1_pair_scan` |
| `US-CRYPTO-ARBITRAGE-R001.2` | **Step 2: OU Estimate.** Agent: compute-engine. Tools: graph_analyze. Verify that each pair has a finite reversion speed and half-life. Depends: none. | `tests/test_crypto_arbitrage.py::test_step2_ou_estimate` |
| `US-CRYPTO-ARBITRAGE-R001.3` | **Step 3: On Chain Check.** Agent: risk-assessor. Tools: graph_query, graph_analyze. Tool: crypto_connector.py OnChainAnalytics. Verify that the output carries a value for whale alerts, funding rates and DEX volumes. Depends: none. | `tests/test_crypto_arbitrage.py::test_step3_onchain` |
| `US-CRYPTO-ARBITRAGE-R001.4` | **Step 4: Risk Check.** Agent: report-generator. Tools: graph_write, document_tools. Tool: emerald_risk_drawdown_check(). Verify that the result is an explicit pass before any order is placed. Depends: none. | `tests/test_crypto_arbitrage.py::test_step4_risk_check` |
| `US-CRYPTO-ARBITRAGE-R001.5` | **Step 5: Execute Arb.** Agent: data-fetcher. Tools: graph_query, sx_search. Tool: emerald_orders_submit(...). Verify that both legs return an order ID and a status. Depends: none. | `tests/test_crypto_arbitrage.py::test_step5_execute` |
| `US-CRYPTO-ARBITRAGE-R001.6` | **Step 6: KG Persistence.** Agent: report-generator. Tools: graph_write. Verify that graph_query returns the stored arbitrage node. Depends: none. | `tests/test_crypto_arbitrage.py::test_step6_persist` |
| `US-CRYPTO-ARBITRAGE-R002` | **The workflow enforces a pre-trade risk gate before Step 5.** Depends: none. | `tests/test_crypto_arbitrage.py::test_risk_gate` |
| `US-CRYPTO-ARBITRAGE-R003` | **The workflow has four failure recovery cases.** Rows: `US-CRYPTO-ARBITRAGE-R003.1` to `.4`. Depends: US-CRYPTO-ARBITRAGE-R003.1, US-CRYPTO-ARBITRAGE-R003.2, US-CRYPTO-ARBITRAGE-R003.3, US-CRYPTO-ARBITRAGE-R003.4. | Every child row. |
| `US-CRYPTO-ARBITRAGE-R003.1` | **Recovery: risk check fails.** Do not submit orders, reduce position size, re-run emerald_risk_drawdown_check(). Depends: none. | `tests/test_crypto_arbitrage.py::test_recovery_risk_check` |
| `US-CRYPTO-ARBITRAGE-R003.2` | **Recovery: only one leg fills.** Close or hedge the filled leg with emerald_orders_submit and record the unfilled leg in the report. Depends: none. | `tests/test_crypto_arbitrage.py::test_recovery_one_leg` |
| `US-CRYPTO-ARBITRAGE-R003.3` | **Recovery: no pairs found.** Extend the lookback window in Step 1 or add exchanges to the scan. Depends: none. | `tests/test_crypto_arbitrage.py::test_recovery_no_pairs` |
| `US-CRYPTO-ARBITRAGE-R003.4` | **Recovery: order submission rejected.** Check exchange credentials and balances, resubmit with corrected size. Depends: none. | `tests/test_crypto_arbitrage.py::test_recovery_rejected` |
| `US-CRYPTO-ARBITRAGE-R004` | **The workflow declares parallel execution_mode and four specialist agents with tool assignments.** Depends: none. | `tests/test_crypto_arbitrage.py::test_declares_specialists_and_tools` |
