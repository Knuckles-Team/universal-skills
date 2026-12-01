# US-FREQTRADE-STRATEGY-DEPLOY — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-FREQTRADE-STRATEGY-DEPLOY-R001` | Every child row. | See each child. |
| T-002 | `US-FREQTRADE-STRATEGY-DEPLOY-R001.1` | `tests/test_freqtrade_strategy_deploy.py::test_step1_code` | The skill invokes data-fetcher with graph_query, sx_search. The test verifies freqtrade-strategy-file and py_compile. |
| T-003 | `US-FREQTRADE-STRATEGY-DEPLOY-R001.2` | `tests/test_freqtrade_strategy_deploy.py::test_step2_hyperopt` | The skill invokes compute-engine with freqtrade hyperopt. The test verifies optimized-hyperparameters output. |
| T-004 | `US-FREQTRADE-STRATEGY-DEPLOY-R001.3` | `tests/test_freqtrade_strategy_deploy.py::test_step3_dryrun` | The skill invokes risk-assessor with graph_analyze. The test verifies dry-run-stability-metrics output. |
| T-005 | `US-FREQTRADE-STRATEGY-DEPLOY-R001.4` | `tests/test_freqtrade_strategy_deploy.py::test_step4_live` | The skill invokes report-generator with graph_write. The test verifies live-deployment-logs and Telegram webhook. |
| T-006 | `US-FREQTRADE-STRATEGY-DEPLOY-R001.5` | `tests/test_freqtrade_strategy_deploy.py::test_step5_persist` | The skill invokes graph_write for KG persistence. The test verifies graph_query returns strategy node. |
| T-007 | `US-FREQTRADE-STRATEGY-DEPLOY-R002` | `tests/test_freqtrade_strategy_deploy.py::test_dryrun_gate` | The skill text states dry-run stability must pass before live deployment. |
| T-008 | `US-FREQTRADE-STRATEGY-DEPLOY-R003` | Every child row. | See each child. |
| T-009 | `US-FREQTRADE-STRATEGY-DEPLOY-R003.1` | `tests/test_freqtrade_strategy_deploy.py::test_recovery_compile` | The failure recovery table has a row for compilation failure with concrete recovery (fix syntax, re-compile). |
| T-010 | `US-FREQTRADE-STRATEGY-DEPLOY-R003.2` | `tests/test_freqtrade_strategy_deploy.py::test_recovery_hyperopt` | The failure recovery table has a row for hyperopt convergence failure with concrete recovery (increase epochs, relax search space). |
| T-011 | `US-FREQTRADE-STRATEGY-DEPLOY-R003.3` | `tests/test_freqtrade_strategy_deploy.py::test_recovery_dryrun` | The failure recovery table has a row for dry-run failure with concrete recovery (fix logic, re-run dry-run). |
| T-012 | `US-FREQTRADE-STRATEGY-DEPLOY-R004` | `tests/test_freqtrade_strategy_deploy.py::test_declares_specialists_and_tools` | The frontmatter has skill_type: workflow, parallel execution_mode, specialist_ids with tool_assignments. |
