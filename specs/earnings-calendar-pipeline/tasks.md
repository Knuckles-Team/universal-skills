# US-EARNINGS-CALENDAR-PIPELINE — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-EARNINGS-CALENDAR-PIPELINE-R001.1 Step 0: web-search. Prove with `test_step0_web_search`.
- [ ] T002 US-EARNINGS-CALENDAR-PIPELINE-R001.2 Step 1: quant-data-ingest. Prove with `test_step1_ingest`.
- [ ] T003 US-EARNINGS-CALENDAR-PIPELINE-R001 The workflow invokes two specialist skills in order. Holds when its child rows hold.
- [ ] T004 US-EARNINGS-CALENDAR-PIPELINE-R002 The workflow enforces scope boundaries. Prove with `test_scope_boundaries`.
- [ ] T005 US-EARNINGS-CALENDAR-PIPELINE-R003.1 Recovery: ticker has no date. Prove with `test_recovery_no_date`.
- [ ] T006 US-EARNINGS-CALENDAR-PIPELINE-R003.2 Recovery: dates in mixed formats. Prove with `test_recovery_mixed_dates`.
- [ ] T007 US-EARNINGS-CALENDAR-PIPELINE-R003.3 Recovery: scope creep (forecast). Prove with `test_recovery_scope_creep`.
- [ ] T008 US-EARNINGS-CALENDAR-PIPELINE-R003 The workflow has three failure recovery cases. Holds when its child rows hold.
- [ ] T009 US-EARNINGS-CALENDAR-PIPELINE-R004 The workflow declares specialist_ids and execution_mode. Prove with `test_declares_specialists_and_mode`.
