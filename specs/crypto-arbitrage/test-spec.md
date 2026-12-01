# US-CRYPTO-ARBITRAGE — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-CRYPTO-ARBITRAGE-R001` | Every child row. | See each child. |
| T-002 | `US-CRYPTO-ARBITRAGE-R001.1` | `tests/test_crypto_arbitrage.py::test_step1_pair_scan` | The skill invokes data-fetcher with graph_query, sx_search. The test verifies pair scan via CointegrationAnalyzer. |
| T-003 | `US-CRYPTO-ARBITRAGE-R001.2` | `tests/test_crypto_arbitrage.py::test_step2_ou_estimate` | The skill invokes compute-engine with graph_analyze. The test verifies OU mean-reversion parameters. |
| T-004 | `US-CRYPTO-ARBITRAGE-R001.3` | `tests/test_crypto_arbitrage.py::test_step3_onchain` | The skill invokes risk-assessor with on-chain signals. The test verifies whale alerts, funding rates, DEX volumes. |
| T-005 | `US-CRYPTO-ARBITRAGE-R001.4` | `tests/test_crypto_arbitrage.py::test_step4_risk_check` | The skill invokes emerald_risk_drawdown_check(). The test verifies explicit pass before any order is placed. |
| T-006 | `US-CRYPTO-ARBITRAGE-R001.5` | `tests/test_crypto_arbitrage.py::test_step5_execute` | The skill invokes emerald_orders_submit(...). The test verifies both legs return order ID and status. |
| T-007 | `US-CRYPTO-ARBITRAGE-R001.6` | `tests/test_crypto_arbitrage.py::test_step6_persist` | The skill invokes graph_write for KG persistence. The test verifies graph_query returns stored node. |
| T-008 | `US-CRYPTO-ARBITRAGE-R002` | `tests/test_crypto_arbitrage.py::test_risk_gate` | The skill text states that Step 5 (submit orders) only runs after Step 4 (risk check) explicitly passes. |
| T-009 | `US-CRYPTO-ARBITRAGE-R003` | Every child row. | See each child. |
| T-010 | `US-CRYPTO-ARBITRAGE-R003.1` | `tests/test_crypto_arbitrage.py::test_recovery_risk_check` | The failure recovery table has a row for risk check fails with concrete recovery (do not submit, reduce size, re-run check). |
| T-011 | `US-CRYPTO-ARBITRAGE-R003.2` | `tests/test_crypto_arbitrage.py::test_recovery_one_leg` | The failure recovery table has a row for one leg fills with concrete recovery (hedge filled leg, record unfilled). |
| T-012 | `US-CRYPTO-ARBITRAGE-R003.3` | `tests/test_crypto_arbitrage.py::test_recovery_no_pairs` | The failure recovery table has a row for no pairs found with concrete recovery (extend lookback, add exchanges). |
| T-013 | `US-CRYPTO-ARBITRAGE-R003.4` | `tests/test_crypto_arbitrage.py::test_recovery_rejected` | The failure recovery table has a row for order rejected with concrete recovery (check credentials, resubmit). |
| T-014 | `US-CRYPTO-ARBITRAGE-R004` | `tests/test_crypto_arbitrage.py::test_declares_specialists_and_tools` | The frontmatter has skill_type: workflow, parallel execution_mode, specialist_ids with tool_assignments. |
