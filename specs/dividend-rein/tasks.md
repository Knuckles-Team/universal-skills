# US-DIVIDEND-REINVESTMENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-DIVIDEND-REINVESTMENT-R001.1 Step 1: Dividend Payment Auditor. Prove with `test_step1_auditor`.
- [ ] T002 US-DIVIDEND-REINVESTMENT-R001.2 Step 2: Target Allocation Solver. Prove with `test_step2_solver`.
- [ ] T003 US-DIVIDEND-REINVESTMENT-R001.3 Step 3: Order Lot Sizing. Prove with `test_step3_sizing`.
- [ ] T004 US-DIVIDEND-REINVESTMENT-R001.4 Step 4: Reinvest Order Runner. Prove with `test_step4_runner`.
- [ ] T005 US-DIVIDEND-REINVESTMENT-R001.5 Step 5: KG Persistence. Prove with `test_step5_persist`.
- [ ] T006 US-DIVIDEND-REINVESTMENT-R001 The workflow invokes five steps with specialist agents. Holds when its child rows hold.
- [ ] T007 US-DIVIDEND-REINVESTMENT-R002 The workflow enforces dividend-balance safety. Prove with `test_balance_safety`.
- [ ] T008 US-DIVIDEND-REINVESTMENT-R003.1 Recovery: empty dividend receipts. Prove with `test_recovery_empty_receipts`.
- [ ] T009 US-DIVIDEND-REINVESTMENT-R003.2 Recovery: solver fails. Prove with `test_recovery_solver_fail`.
- [ ] T010 US-DIVIDEND-REINVESTMENT-R003.3 Recovery: order execution fails. Prove with `test_recovery_order_fail`.
- [ ] T011 US-DIVIDEND-REINVESTMENT-R003 The workflow has at least three failure recovery cases. Holds when its child rows hold.
- [ ] T012 US-DIVIDEND-REINVESTMENT-R004 The workflow declares parallel execution_mode and four specialist agents with tool assignments. Prove with `test_declares_specialists_and_tools`.
