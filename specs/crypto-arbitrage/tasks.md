# US-CRYPTO-ARBITRAGE — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-CRYPTO-ARBITRAGE-R001.1 Step 1: Pair Scan. Prove with `test_step1_pair_scan`.
- [ ] T002 US-CRYPTO-ARBITRAGE-R001.2 Step 2: OU Estimate. Prove with `test_step2_ou_estimate`.
- [ ] T003 US-CRYPTO-ARBITRAGE-R001.3 Step 3: On Chain Check. Prove with `test_step3_onchain`.
- [ ] T004 US-CRYPTO-ARBITRAGE-R001.4 Step 4: Risk Check. Prove with `test_step4_risk_check`.
- [ ] T005 US-CRYPTO-ARBITRAGE-R001.5 Step 5: Execute Arb. Prove with `test_step5_execute`.
- [ ] T006 US-CRYPTO-ARBITRAGE-R001.6 Step 6: KG Persistence. Prove with `test_step6_persist`.
- [ ] T007 US-CRYPTO-ARBITRAGE-R001 The workflow invokes six steps with specialist agents. Holds when its child rows hold.
- [ ] T008 US-CRYPTO-ARBITRAGE-R002 The workflow enforces a pre-trade risk gate before Step 5. Prove with `test_risk_gate`.
- [ ] T009 US-CRYPTO-ARBITRAGE-R003.1 Recovery: risk check fails. Prove with `test_recovery_risk_check`.
- [ ] T010 US-CRYPTO-ARBITRAGE-R003.2 Recovery: only one leg fills. Prove with `test_recovery_one_leg`.
- [ ] T011 US-CRYPTO-ARBITRAGE-R003.3 Recovery: no pairs found. Prove with `test_recovery_no_pairs`.
- [ ] T012 US-CRYPTO-ARBITRAGE-R003.4 Recovery: order submission rejected. Prove with `test_recovery_rejected`.
- [ ] T013 US-CRYPTO-ARBITRAGE-R003 The workflow has four failure recovery cases. Holds when its child rows hold.
- [ ] T014 US-CRYPTO-ARBITRAGE-R004 The workflow declares parallel execution_mode and four specialist agents with tool assignments. Prove with `test_declares_specialists_and_tools`.
