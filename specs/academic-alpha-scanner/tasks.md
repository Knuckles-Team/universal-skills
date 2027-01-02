# US-ACADEMIC-ALPHA-SCANNER — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-ACADEMIC-ALPHA-SCANNER-R001.1 Step 0: scholarx-operations. Prove with `test_step0_scholarx`.
- [ ] T002 US-ACADEMIC-ALPHA-SCANNER-R001.2 Step 1: citation-auditor. Prove with `test_step1_citation_audit`.
- [ ] T003 US-ACADEMIC-ALPHA-SCANNER-R001.3 Step 2: factor-hypothesis-extractor. Prove with `test_step2_factor_extraction`.
- [ ] T004 US-ACADEMIC-ALPHA-SCANNER-R001.4 Step 3: quant-data-ingest. Prove with `test_step3_data_ingest`.
- [ ] T005 US-ACADEMIC-ALPHA-SCANNER-R001.5 Step 4: qlib-backtester. Prove with `test_step4_backtest`.
- [ ] T006 US-ACADEMIC-ALPHA-SCANNER-R001 The workflow invokes exactly five specialist skills in order. Holds when its child rows hold.
- [ ] T007 US-ACADEMIC-ALPHA-SCANNER-R002 The workflow forbids live trades. Prove with `test_forbids_live_trades`.
- [ ] T008 US-ACADEMIC-ALPHA-SCANNER-R003.1 Recovery: empty paper_source_packet. Prove with `test_recovery_empty_papers`.
- [ ] T009 US-ACADEMIC-ALPHA-SCANNER-R003.2 Recovery: hypotheses lack evidence links. Prove with `test_recovery_no_evidence`.
- [ ] T010 US-ACADEMIC-ALPHA-SCANNER-R003.3 Recovery: dataset misses instruments. Prove with `test_recovery_missing_instruments`.
- [ ] T011 US-ACADEMIC-ALPHA-SCANNER-R003.4 Recovery: backtest fails to start. Prove with `test_recovery_backtest_fail`.
- [ ] T012 US-ACADEMIC-ALPHA-SCANNER-R003 The workflow has four concrete failure recovery cases. Holds when its child rows hold.
- [ ] T013 US-ACADEMIC-ALPHA-SCANNER-R004 The workflow declares specialist_ids and execution_mode. Prove with `test_declares_specialists_and_mode`.
