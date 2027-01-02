# US-ALPHA-FACTOR-MINING — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-ALPHA-FACTOR-MINING-R001.1 Step 1: Technical Alpha. Prove with `test_step1_technical`.
- [ ] T002 US-ALPHA-FACTOR-MINING-R001.2 Step 2: Fundamental Alpha. Prove with `test_step2_fundamental`.
- [ ] T003 US-ALPHA-FACTOR-MINING-R001.3 Step 3: Sentiment Alpha. Prove with `test_step3_sentiment`.
- [ ] T004 US-ALPHA-FACTOR-MINING-R001.4 Step 4: Factor Fusion. Prove with `test_step4_fusion`.
- [ ] T005 US-ALPHA-FACTOR-MINING-R001.5 Step 5: KG Persistence. Prove with `test_step5_persist`.
- [ ] T006 US-ALPHA-FACTOR-MINING-R001 The workflow invokes five steps with specialist agents in DAG order. Holds when its child rows hold.
- [ ] T007 US-ALPHA-FACTOR-MINING-R002 The workflow declares parallel execution_mode and four specialist agents with tool assignments. Prove with `test_declares_specialists_and_tools`.
- [ ] T008 US-ALPHA-FACTOR-MINING-R003.1 Recovery: empty factor series. Prove with `test_recovery_empty_factor`.
- [ ] T009 US-ALPHA-FACTOR-MINING-R003.2 Recovery: fusion fails on collinearity. Prove with `test_recovery_collinearity`.
- [ ] T010 US-ALPHA-FACTOR-MINING-R003.3 Recovery: infeasible weights. Prove with `test_recovery_infeasible`.
- [ ] T011 US-ALPHA-FACTOR-MINING-R003.4 Recovery: KG write rejected. Prove with `test_recovery_kg_write`.
- [ ] T012 US-ALPHA-FACTOR-MINING-R003 The workflow has four failure recovery cases. Holds when its child rows hold.
- [ ] T013 US-ALPHA-FACTOR-MINING-R004 The workflow fuses three parallel factor sets and optimizes portfolio weights. Prove with `test_fuses_and_optimizes`.
