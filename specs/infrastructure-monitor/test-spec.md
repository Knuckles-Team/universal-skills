# US-INFRASTRUCTURE-MONITOR — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-INFRASTRUCTURE-MONITOR-R001` | Every child row. | See each child. |
| T-002 | `US-INFRASTRUCTURE-MONITOR-R001.1` | `tests/test_infrastructure_monitor.py::test_step1_containers` | The skill invokes portainer_list_containers(). The test verifies container health check. |
| T-003 | `US-INFRASTRUCTURE-MONITOR-R001.2` | `tests/test_infrastructure_monitor.py::test_step2_traces` | The skill invokes langfuse_trace_list(tags=["finance"]). The test verifies error traces output. |
| T-004 | `US-INFRASTRUCTURE-MONITOR-R001.3` | `tests/test_infrastructure_monitor.py::test_step3_resources` | The skill invokes systems_manager resource checks. The test verifies disk/memory/CPU readings. |
| T-005 | `US-INFRASTRUCTURE-MONITOR-R001.4` | `tests/test_infrastructure_monitor.py::test_step4_dns` | The skill invokes technitium_dns_get_records(). The test verifies DNS resolution. |
| T-006 | `US-INFRASTRUCTURE-MONITOR-R001.5` | `tests/test_infrastructure_monitor.py::test_step5_persist` | The skill invokes graph_write with HealthSnapshot node_type. The test verifies node id returned. |
| T-007 | `US-INFRASTRUCTURE-MONITOR-R001.6` | `tests/test_infrastructure_monitor.py::test_step6_discover` | The skill invokes docker logs analysis for anomalies. The test verifies recommended rules output. |
| T-008 | `US-INFRASTRUCTURE-MONITOR-R002` | `tests/test_infrastructure_monitor.py::test_max_concurrent` | The skill frontmatter has max_concurrent: 1 and cron schedule. |
| T-009 | `US-INFRASTRUCTURE-MONITOR-R003` | Every child row. | See each child. |
| T-010 | `US-INFRASTRUCTURE-MONITOR-R003.1` | `tests/test_infrastructure_monitor.py::test_recovery_portainer` | The failure recovery table has a row for portainer failure with concrete recovery (confirm reachability, record failure, alert). |
| T-011 | `US-INFRASTRUCTURE-MONITOR-R003.2` | `tests/test_infrastructure_monitor.py::test_recovery_langfuse` | The failure recovery table has a row for langfuse empty with concrete recovery (query without tag, flag missing). |
| T-012 | `US-INFRASTRUCTURE-MONITOR-R003.3` | `tests/test_infrastructure_monitor.py::test_recovery_graph_write` | The failure recovery table has a row for graph_write rejected with concrete recovery (run natively, store once succeeds). |
| T-013 | `US-INFRASTRUCTURE-MONITOR-R003.4` | `tests/test_infrastructure_monitor.py::test_recovery_cron_overlap` | The failure recovery table has a row for cron overlap with concrete recovery (check slow step, raise timeout). |
| T-014 | `US-INFRASTRUCTURE-MONITOR-R004` | `tests/test_infrastructure_monitor.py::test_cron_schedule` | The skill frontmatter has cron: minute "0,15,30,45" and timezone. |
