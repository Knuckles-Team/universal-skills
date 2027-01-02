# US-AUTOMATED-TEARSHEET — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-AUTOMATED-TEARSHEET-R001.1 Step 0: quant-data-ingest. Prove with `test_step0_ingest`.
- [ ] T002 US-AUTOMATED-TEARSHEET-R001.2 Step 1: qlib-backtester. Prove with `test_step1_backtest`.
- [ ] T003 US-AUTOMATED-TEARSHEET-R001.3 Step 2: document-converter. Prove with `test_step2_tearsheet`.
- [ ] T004 US-AUTOMATED-TEARSHEET-R001 The workflow invokes three specialist skills in order. Holds when its child rows hold.
- [ ] T005 US-AUTOMATED-TEARSHEET-R002 The workflow forbids live trades. Prove with `test_forbids_live_trades`.
- [ ] T006 US-AUTOMATED-TEARSHEET-R003.1 Recovery: dataset misses instruments. Prove with `test_recovery_missing_instruments`.
- [ ] T007 US-AUTOMATED-TEARSHEET-R003.2 Recovery: backtest errors on strategy. Prove with `test_recovery_backtest_error`.
- [ ] T008 US-AUTOMATED-TEARSHEET-R003.3 Recovery: tearsheet metrics differ. Prove with `test_recovery_metrics_diff`.
- [ ] T009 US-AUTOMATED-TEARSHEET-R003 The workflow has three concrete failure recovery cases. Holds when its child rows hold.
- [ ] T010 US-AUTOMATED-TEARSHEET-R004 The workflow declares specialist_ids and execution_mode. Prove with `test_declares_specialists_and_mode`.
