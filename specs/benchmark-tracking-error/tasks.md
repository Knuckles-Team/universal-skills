# US-BENCHMARK-TRACKING-ERROR — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-BENCHMARK-TRACKING-ERROR-R001.1 Step 1: Benchmark Returns Collector. Prove with `test_step1_returns`.
- [ ] T002 US-BENCHMARK-TRACKING-ERROR-R001.2 Step 2: Tracking Error Calculator. Prove with `test_step2_tracking_error`.
- [ ] T003 US-BENCHMARK-TRACKING-ERROR-R001.3 Step 3: Return Attribution Engine. Prove with `test_step3_attribution`.
- [ ] T004 US-BENCHMARK-TRACKING-ERROR-R001.4 Step 4: Drift Alert Dispatch. Prove with `test_step4_alerts`.
- [ ] T005 US-BENCHMARK-TRACKING-ERROR-R001.5 Step 5: KG Persistence. Prove with `test_step5_persist`.
- [ ] T006 US-BENCHMARK-TRACKING-ERROR-R001 The workflow invokes five steps with specialist agents in DAG order. Holds when its child rows hold.
- [ ] T007 US-BENCHMARK-TRACKING-ERROR-R002 The workflow declares parallel execution_mode and specialist agents with tool assignments. Prove with `test_declares_specialists_and_tools`.
- [ ] T008 US-BENCHMARK-TRACKING-ERROR-R003.1 Recovery: return series misaligned. Prove with `test_recovery_misaligned`.
- [ ] T009 US-BENCHMARK-TRACKING-ERROR-R003.2 Recovery: tracking error is NaN. Prove with `test_recovery_nan`.
- [ ] T010 US-BENCHMARK-TRACKING-ERROR-R003.3 Recovery: attribution does not sum. Prove with `test_recovery_attr_sum`.
- [ ] T011 US-BENCHMARK-TRACKING-ERROR-R003.4 Recovery: alerts not dispatched. Prove with `test_recovery_alerts`.
- [ ] T012 US-BENCHMARK-TRACKING-ERROR-R003 The workflow has four concrete failure recovery cases. Holds when its child rows hold.
