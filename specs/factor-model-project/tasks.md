# US-FACTOR-MODEL-PROJECT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-FACTOR-MODEL-PROJECT-R001.1 Step 1: fetch-french-factors. Prove with `test_step1_french`.
- [ ] T002 US-FACTOR-MODEL-PROJECT-R001.2 Step 2: fetch-returns. Prove with `test_step2_returns`.
- [ ] T003 US-FACTOR-MODEL-PROJECT-R001.3 Step 3: regression. Prove with `test_step3_ols`.
- [ ] T004 US-FACTOR-MODEL-PROJECT-R001.4 Step 4: interpret. Prove with `test_step4_interpret`.
- [ ] T005 US-FACTOR-MODEL-PROJECT-R001.5 Step 5: publish. Prove with `test_step5_github`.
- [ ] T006 US-FACTOR-MODEL-PROJECT-R001.6 Step 6: KG persistence. Prove with `test_step6_persist`.
- [ ] T007 US-FACTOR-MODEL-PROJECT-R001 The workflow invokes six steps across data-science-mcp, statsmodels, GitHub, and graph_write. Holds when its child rows hold.
- [ ] T008 US-FACTOR-MODEL-PROJECT-R002 The workflow verifies output at each step. Prove with `test_verifications`.
- [ ] T009 US-FACTOR-MODEL-PROJECT-R003.1 Recovery: date indices do not align. Prove with `test_recovery_date_alignment`.
- [ ] T010 US-FACTOR-MODEL-PROJECT-R003.2 Recovery: regression has very low R-squared. Prove with `test_recovery_ols`.
- [ ] T011 US-FACTOR-MODEL-PROJECT-R003.3 Recovery: GitHub publish fails. Prove with `test_recovery_github`.
- [ ] T012 US-FACTOR-MODEL-PROJECT-R003 The workflow has three failure recovery cases. Holds when its child rows hold.
