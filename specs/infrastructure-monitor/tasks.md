# US-INFRASTRUCTURE-MONITOR — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-INFRASTRUCTURE-MONITOR-R001.1 Step 1: container-health. Prove with `test_step1_containers`.
- [ ] T002 US-INFRASTRUCTURE-MONITOR-R001.2 Step 2: error-traces. Prove with `test_step2_traces`.
- [ ] T003 US-INFRASTRUCTURE-MONITOR-R001.3 Step 3: system-resources. Prove with `test_step3_resources`.
- [ ] T004 US-INFRASTRUCTURE-MONITOR-R001.4 Step 4: dns-check. Prove with `test_step4_dns`.
- [ ] T005 US-INFRASTRUCTURE-MONITOR-R001.5 Step 5: kg-persist. Prove with `test_step5_persist`.
- [ ] T006 US-INFRASTRUCTURE-MONITOR-R001.6 Step 6: discover. Prove with `test_step6_discover`.
- [ ] T007 US-INFRASTRUCTURE-MONITOR-R001 The workflow invokes six steps with monitoring tools. Holds when its child rows hold.
- [ ] T008 US-INFRASTRUCTURE-MONITOR-R002 The workflow enforces single-concurrent cron execution (max_concurrent: 1). Prove with `test_max_concurrent`.
- [ ] T009 US-INFRASTRUCTURE-MONITOR-R003.1 Recovery: portainer errors/times out. Prove with `test_recovery_portainer`.
- [ ] T010 US-INFRASTRUCTURE-MONITOR-R003.2 Recovery: `langfuse` returns nothing. Prove with `test_recovery_langfuse`.
- [ ] T011 US-INFRASTRUCTURE-MONITOR-R003.3 Recovery: graph_write rejected. Prove with `test_recovery_graph_write`.
- [ ] T012 US-INFRASTRUCTURE-MONITOR-R003.4 Recovery: cron run overlaps previous. Prove with `test_recovery_cron_overlap`.
- [ ] T013 US-INFRASTRUCTURE-MONITOR-R003 The workflow has four failure recovery cases. Holds when its child rows hold.
- [ ] T014 US-INFRASTRUCTURE-MONITOR-R004 The workflow runs on a cron schedule (0,15,30,45). Prove with `test_cron_schedule`.
