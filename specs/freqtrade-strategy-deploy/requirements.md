# US-FREQTRADE-STRATEGY-DEPLOY requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_freqtrade_strategy_deploy.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-FREQTRADE-STRATEGY-DEPLOY-R001` | **The workflow invokes five steps with specialist agents.** Rows: `US-FREQTRADE-STRATEGY-DEPLOY-R001.1` to `.5`. Depends: US-FREQTRADE-STRATEGY-DEPLOY-R001.1, US-FREQTRADE-STRATEGY-DEPLOY-R001.2, US-FREQTRADE-STRATEGY-DEPLOY-R001.3, US-FREQTRADE-STRATEGY-DEPLOY-R001.4, US-FREQTRADE-STRATEGY-DEPLOY-R001.5. | Every child row. |
| `US-FREQTRADE-STRATEGY-DEPLOY-R001.1` | **Step 1: Code the strategy.** Agent: data-fetcher. Tools: graph_query, sx_search. Verify that freqtrade-strategy-file passes `python3 -m py_compile`. Depends: none. | `tests/test_freqtrade_strategy_deploy.py::test_step1_code` |
| `US-FREQTRADE-STRATEGY-DEPLOY-R001.2` | **Step 2: Tune parameters.** Agent: compute-engine. Tool: freqtrade hyperopt. Verify that optimized-hyperparameters lists best epoch results. Depends: none. | `tests/test_freqtrade_strategy_deploy.py::test_step2_hyperopt` |
| `US-FREQTRADE-STRATEGY-DEPLOY-R001.3` | **Step 3: Dry-run.** Agent: risk-assessor. Tool: graph_analyze. Verify that dry-run-stability-metrics shows a connected exchange and no errors. Depends: none. | `tests/test_freqtrade_strategy_deploy.py::test_step3_dryrun` |
| `US-FREQTRADE-STRATEGY-DEPLOY-R001.4` | **Step 4: Live deployment.** Agent: report-generator. Tools: graph_write. Verify that live-deployment-logs shows the Telegram webhook registered. Depends: none. | `tests/test_freqtrade_strategy_deploy.py::test_step4_live` |
| `US-FREQTRADE-STRATEGY-DEPLOY-R001.5` | **Step 5: KG Persistence.** Tool: graph_write. Verify that graph_query returns the new strategy node. Depends: none. | `tests/test_freqtrade_strategy_deploy.py::test_step5_persist` |
| `US-FREQTRADE-STRATEGY-DEPLOY-R002` | **The workflow enforces dry-run stability before live deployment.** Depends: none. | `tests/test_freqtrade_strategy_deploy.py::test_dryrun_gate` |
| `US-FREQTRADE-STRATEGY-DEPLOY-R003` | **The workflow has three failure recovery cases.** Rows: `US-FREQTRADE-STRATEGY-DEPLOY-R003.1` to `.3`. Depends: US-FREQTRADE-STRATEGY-DEPLOY-R003.1, US-FREQTRADE-STRATEGY-DEPLOY-R003.2, US-FREQTRADE-STRATEGY-DEPLOY-R003.3. | Every child row. |
| `US-FREQTRADE-STRATEGY-DEPLOY-R003.1` | **Recovery: strategy compilation fails.** Fix the Python syntax and re-compile. Depends: none. | `tests/test_freqtrade_strategy_deploy.py::test_recovery_compile` |
| `US-FREQTRADE-STRATEGY-DEPLOY-R003.2` | **Recovery: hyperopt fails to converge.** Increase epochs or relax the search space and re-run. Depends: none. | `tests/test_freqtrade_strategy_deploy.py::test_recovery_hyperopt` |
| `US-FREQTRADE-STRATEGY-DEPLOY-R003.3` | **Recovery: dry-run fails.** Fix the strategy logic and re-run the dry-run. Depends: none. | `tests/test_freqtrade_strategy_deploy.py::test_recovery_dryrun` |
| `US-FREQTRADE-STRATEGY-DEPLOY-R004` | **The workflow declares parallel execution_mode and four specialist agents with tool assignments.** Depends: none. | `tests/test_freqtrade_strategy_deploy.py::test_declares_specialists_and_tools` |
