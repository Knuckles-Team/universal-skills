# US-FACTOR-EXPOSURE-MONITOR — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-FACTOR-EXPOSURE-MONITOR-R001.1 Step 0: quant-data-ingest. Prove with `test_step0_ingest`.
- [ ] T002 US-FACTOR-EXPOSURE-MONITOR-R001.2 Step 1: qlib-backtester. Prove with `test_step1_exposure`.
- [ ] T003 US-FACTOR-EXPOSURE-MONITOR-R001 The workflow invokes two specialist skills in order. Holds when its child rows hold.
- [ ] T004 US-FACTOR-EXPOSURE-MONITOR-R002 The workflow enforces no factor discovery. Prove with `test_scope_boundaries`.
- [ ] T005 US-FACTOR-EXPOSURE-MONITOR-R003.1 Recovery: dataset misses instruments. Prove with `test_recovery_missing_instruments`.
- [ ] T006 US-FACTOR-EXPOSURE-MONITOR-R003.2 Recovery: backtest fails on factor set. Prove with `test_recovery_backtest_fail`.
- [ ] T007 US-FACTOR-EXPOSURE-MONITOR-R003.3 Recovery: scope creep (discover factors). Prove with `test_recovery_scope_creep`.
- [ ] T008 US-FACTOR-EXPOSURE-MONITOR-R003 The workflow has three failure recovery cases. Holds when its child rows hold.
- [ ] T009 US-FACTOR-EXPOSURE-MONITOR-R004 The workflow declares specialist_ids and execution_mode. Prove with `test_declares_specialists_and_mode`.
