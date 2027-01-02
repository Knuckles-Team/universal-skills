# US-ESG-SCREENING-PIPELINE — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-ESG-SCREENING-PIPELINE-R001.1 Step 0: web-search. Prove with `test_step0_web_search`.
- [ ] T002 US-ESG-SCREENING-PIPELINE-R001.2 Step 1: quant-data-ingest. Prove with `test_step1_ingest`.
- [ ] T003 US-ESG-SCREENING-PIPELINE-R001.3 Step 2: data-quality-auditor. Prove with `test_step2_quality`.
- [ ] T004 US-ESG-SCREENING-PIPELINE-R001 The workflow invokes three specialist skills in order. Holds when its child rows hold.
- [ ] T005 US-ESG-SCREENING-PIPELINE-R002 The workflow enforces scope boundaries. Prove with `test_scope_boundaries`.
- [ ] T006 US-ESG-SCREENING-PIPELINE-R003.1 Recovery: company has no disclosure. Prove with `test_recovery_no_disclosure`.
- [ ] T007 US-ESG-SCREENING-PIPELINE-R003.2 Recovery: quality report shows many failures. Prove with `test_recovery_quality_fail`.
- [ ] T008 US-ESG-SCREENING-PIPELINE-R003.3 Recovery: scope creep (compute ESG score). Prove with `test_recovery_scope_creep`.
- [ ] T009 US-ESG-SCREENING-PIPELINE-R003 The workflow has three failure recovery cases. Holds when its child rows hold.
- [ ] T010 US-ESG-SCREENING-PIPELINE-R004 The workflow declares specialist_ids and execution_mode. Prove with `test_declares_specialists_and_mode`.
