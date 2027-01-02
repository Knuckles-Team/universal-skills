# US-ALPHA-DISCOVERY — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-ALPHA-DISCOVERY-R001.1 Step 1: data-ingest. Prove with `test_step1_data_ingest`.
- [ ] T002 US-ALPHA-DISCOVERY-R001.2 Step 2: feature-engineering. Prove with `test_step2_feature_engineering`.
- [ ] T003 US-ALPHA-DISCOVERY-R001.3 Step 3: regime-detection. Prove with `test_step3_regime_detection`.
- [ ] T004 US-ALPHA-DISCOVERY-R001.4 Step 4: signal-fusion. Prove with `test_step4_signal_fusion`.
- [ ] T005 US-ALPHA-DISCOVERY-R001.5 Step 5: kg-persist. Prove with `test_step5_kg_persist`.
- [ ] T006 US-ALPHA-DISCOVERY-R001 The workflow invokes five tool calls in DAG order. Holds when its child rows hold.
- [ ] T007 US-ALPHA-DISCOVERY-R002 The workflow verifies output at each step. Prove with `test_verifications_at_each_step`.
- [ ] T008 US-ALPHA-DISCOVERY-R003.1 Recovery: empty historical data. Prove with `test_recovery_empty_data`.
- [ ] T009 US-ALPHA-DISCOVERY-R003.2 Recovery: fusion has too few inputs. Prove with `test_recovery_fusion_inputs`.
- [ ] T010 US-ALPHA-DISCOVERY-R003.3 Recovery: graph_write rejected. Prove with `test_recovery_graph_write`.
- [ ] T011 US-ALPHA-DISCOVERY-R003 The workflow has three failure recovery cases. Holds when its child rows hold.
- [ ] T012 US-ALPHA-DISCOVERY-R004 The workflow declares DAG execution with arbora offload. Prove with `test_declares_dag_and_offload`.
