# US-FREQTRADE-STRATEGY-DEPLOY — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-FREQTRADE-STRATEGY-DEPLOY-R001.1 Step 1: Code the strategy. Prove with `test_step1_code`.
- [ ] T002 US-FREQTRADE-STRATEGY-DEPLOY-R001.2 Step 2: Tune parameters. Prove with `test_step2_hyperopt`.
- [ ] T003 US-FREQTRADE-STRATEGY-DEPLOY-R001.3 Step 3: Dry-run. Prove with `test_step3_dryrun`.
- [ ] T004 US-FREQTRADE-STRATEGY-DEPLOY-R001.4 Step 4: Live deployment. Prove with `test_step4_live`.
- [ ] T005 US-FREQTRADE-STRATEGY-DEPLOY-R001.5 Step 5: KG Persistence. Prove with `test_step5_persist`.
- [ ] T006 US-FREQTRADE-STRATEGY-DEPLOY-R001 The workflow invokes five steps with specialist agents. Holds when its child rows hold.
- [ ] T007 US-FREQTRADE-STRATEGY-DEPLOY-R002 The workflow enforces dry-run stability before live deployment. Prove with `test_dryrun_gate`.
- [ ] T008 US-FREQTRADE-STRATEGY-DEPLOY-R003.1 Recovery: strategy compilation fails. Prove with `test_recovery_compile`.
- [ ] T009 US-FREQTRADE-STRATEGY-DEPLOY-R003.2 Recovery: hyperopt fails to converge. Prove with `test_recovery_hyperopt`.
- [ ] T010 US-FREQTRADE-STRATEGY-DEPLOY-R003.3 Recovery: dry-run fails. Prove with `test_recovery_dryrun`.
- [ ] T011 US-FREQTRADE-STRATEGY-DEPLOY-R003 The workflow has three failure recovery cases. Holds when its child rows hold.
- [ ] T012 US-FREQTRADE-STRATEGY-DEPLOY-R004 The workflow declares parallel execution_mode and four specialist agents with tool assignments. Prove with `test_declares_specialists_and_tools`.
