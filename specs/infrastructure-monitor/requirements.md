# US-INFRASTRUCTURE-MONITOR requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_infrastructure_monitor.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-INFRASTRUCTURE-MONITOR-R001` | **The workflow invokes six steps with monitoring tools.** Rows: `US-INFRASTRUCTURE-MONITOR-R001.1` to `.6`. Depends: US-INFRASTRUCTURE-MONITOR-R001.1, US-INFRASTRUCTURE-MONITOR-R001.2, US-INFRASTRUCTURE-MONITOR-R001.3, US-INFRASTRUCTURE-MONITOR-R001.4, US-INFRASTRUCTURE-MONITOR-R001.5, US-INFRASTRUCTURE-MONITOR-R001.6. | Every child row. |
| `US-INFRASTRUCTURE-MONITOR-R001.1` | **Step 1: container-health.** Tool: portainer_list_containers(). Verify that every trading service appears and none is unhealthy or restarting. Depends: none. | `tests/test_infrastructure_monitor.py::test_step1_containers` |
| `US-INFRASTRUCTURE-MONITOR-R001.2` | **Step 2: error-traces.** Tool: langfuse_trace_list(tags=["finance"]). Verify that the result is returned and error traces are noted. Depends: none. | `tests/test_infrastructure_monitor.py::test_step2_traces` |
| `US-INFRASTRUCTURE-MONITOR-R001.3` | **Step 3: system-resources.** Tool: systems_manager. Verify that each node returned a reading for all three resources. Depends: none. | `tests/test_infrastructure_monitor.py::test_step3_resources` |
| `US-INFRASTRUCTURE-MONITOR-R001.4` | **Step 4: dns-check.** Tool: technitium_dns_get_records(). Verify that every trading service name resolves to a record. Depends: none. | `tests/test_infrastructure_monitor.py::test_step4_dns` |
| `US-INFRASTRUCTURE-MONITOR-R001.5` | **Step 5: kg-persist.** Tool: graph_write(action="add_node", node_type="HealthSnapshot"). Verify that the call returns a node id. Depends: none. | `tests/test_infrastructure_monitor.py::test_step5_persist` |
| `US-INFRASTRUCTURE-MONITOR-R001.6` | **Step 6: discover.** Tool: docker logs analysis. Verify that the output lists each recommended rule. Depends: none. | `tests/test_infrastructure_monitor.py::test_step6_discover` |
| `US-INFRASTRUCTURE-MONITOR-R002` | **The workflow enforces single-concurrent cron execution (max_concurrent: 1).** Depends: none. | `tests/test_infrastructure_monitor.py::test_max_concurrent` |
| `US-INFRASTRUCTURE-MONITOR-R003` | **The workflow has four failure recovery cases.** Rows: `US-INFRASTRUCTURE-MONITOR-R003.1` to `.4`. Depends: US-INFRASTRUCTURE-MONITOR-R003.1, US-INFRASTRUCTURE-MONITOR-R003.2, US-INFRASTRUCTURE-MONITOR-R003.3, US-INFRASTRUCTURE-MONITOR-R003.4. | Every child row. |
| `US-INFRASTRUCTURE-MONITOR-R003.1` | **Recovery: portainer errors/times out.** Confirm MCP server reachable, record failure in HealthSnapshot, alert. Depends: none. | `tests/test_infrastructure_monitor.py::test_recovery_portainer` |
| `US-INFRASTRUCTURE-MONITOR-R003.2` | **Recovery: langfuse returns nothing.** Query without the tag filter, flag the missing tag. Depends: none. | `tests/test_infrastructure_monitor.py::test_recovery_langfuse` |
| `US-INFRASTRUCTURE-MONITOR-R003.3` | **Recovery: graph_write rejected.** Run steps natively, store snapshot once graph_write succeeds. Depends: none. | `tests/test_infrastructure_monitor.py::test_recovery_graph_write` |
| `US-INFRASTRUCTURE-MONITOR-R003.4` | **Recovery: cron run overlaps previous.** Check previous run's slow step, raise its timeout. Depends: none. | `tests/test_infrastructure_monitor.py::test_recovery_cron_overlap` |
| `US-INFRASTRUCTURE-MONITOR-R004` | **The workflow runs on a cron schedule (0,15,30,45).** Depends: none. | `tests/test_infrastructure_monitor.py::test_cron_schedule` |
