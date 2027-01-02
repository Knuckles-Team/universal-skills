# US-ALTERNATIVE-DATA-PIPELINE — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-ALTERNATIVE-DATA-PIPELINE-R001.1 Step 0: web-search. Prove with `test_step0_web_search`.
- [ ] T002 US-ALTERNATIVE-DATA-PIPELINE-R001.2 Step 1: web-crawler. Prove with `test_step1_web_crawler`.
- [ ] T003 US-ALTERNATIVE-DATA-PIPELINE-R001.3 Step 2: quant-data-ingest. Prove with `test_step2_data_ingest`.
- [ ] T004 US-ALTERNATIVE-DATA-PIPELINE-R001.4 Step 3: data-quality-auditor. Prove with `test_step3_quality_audit`.
- [ ] T005 US-ALTERNATIVE-DATA-PIPELINE-R001 The workflow invokes four specialist skills in order. Holds when its child rows hold.
- [ ] T006 US-ALTERNATIVE-DATA-PIPELINE-R002 The workflow forbids trades from alt-data. Prove with `test_forbids_trades`.
- [ ] T007 US-ALTERNATIVE-DATA-PIPELINE-R003.1 Recovery: source packet is empty. Prove with `test_recovery_empty_sources`.
- [ ] T008 US-ALTERNATIVE-DATA-PIPELINE-R003.2 Recovery: crawl returns blank pages. Prove with `test_recovery_blank_pages`.
- [ ] T009 US-ALTERNATIVE-DATA-PIPELINE-R003.3 Recovery: ingest rejects records. Prove with `test_recovery_ingest_reject`.
- [ ] T010 US-ALTERNATIVE-DATA-PIPELINE-R003.4 Recovery: quality report fails rules. Prove with `test_recovery_quality_fail`.
- [ ] T011 US-ALTERNATIVE-DATA-PIPELINE-R003 The workflow has four failure recovery cases. Holds when its child rows hold.
- [ ] T012 US-ALTERNATIVE-DATA-PIPELINE-R004 The workflow declares specialist_ids and execution_mode. Prove with `test_declares_specialists_and_mode`.
