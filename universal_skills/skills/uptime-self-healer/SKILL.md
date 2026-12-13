---
name: uptime-self-healer
description: Detect down services in Uptime Kuma and automatically restore them using Container Manager or Portainer
metadata:
  version: '1.9.0'
  spec_digest: '863b3f2ffc87f5c00d01bc4adcde349f65c3671c1b787959313083feb48c3e99'
  version: '1.9.0'
  domain: infrastructure-workflows
  skill_type: workflow
  tags:
    - infra
    - self-healing
    - uptime-kuma
  requires:
    - uptime-kuma-agent
    - container-manager-mcp
    - portainer-agent
    - tunnel-manager
---

# Uptime Kuma Self-Healer Workflow

Query Uptime Kuma monitor lists for inactive/down status metrics, auto-resolve targeting strategies, and invoke container, stack, or host interventions to heal services.

<!-- spec:begin -->
## Goal

Detect down services in Uptime Kuma and automatically restore them using Container Manager or Portainer

## Steps

1. Read all monitors with `uptime_kuma_get_monitors`.
   - Run: `uptime_kuma_get_monitors`
   - Verify: The response lists each monitor and its status.
2. Isolate down monitors and ask the user (skill `user-interaction`) to confirm healing.
   - Run: `user-interaction`
   - Verify: The user's explicit confirmation is recorded.
3. Inspect the container and its event log with `container_manager_mcp`, and the stack with `portainer-agent`.
   - Run: `container_manager_mcp`
   - Verify: The failure cause is identified.
4. Restart with `docker_restart_container` or redeploy via `portainer-agent`.
   - Run: `docker_restart_container`
   - Verify: The container reports running.
5. Poll `uptime_kuma_get_heartbeats` for the monitor.
   - Run: `uptime_kuma_get_heartbeats`
   - Verify: The latest heartbeat status is up.
6. Deliver the recovery report with `user-interaction`.
   - Run: `user-interaction`
   - Verify: It includes the timeline from detection to recovery.

## Outputs

- It includes the timeline from detection to recovery.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The response lists each monitor and its status | Stop, read the output of `uptime_kuma_get_monitors`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: The user's explicit confirmation is recorded | Stop, read the output of `user-interaction`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: The failure cause is identified | Stop, read the output of `container_manager_mcp`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: The container reports running | Stop, read the output of `docker_restart_container`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: The latest heartbeat status is up | Wait for the monitor interval and call `uptime_kuma_get_heartbeats` again. |
| Step 6 fails | The check did not hold: It includes the timeline from detection to recovery | Stop, read the output of `user-interaction`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 0: read-monitor-states [skill: uptime-kuma-agent]
Retrieve current states for all configured system monitors using `uptime_kuma_get_monitors`.

### Step 1: confirm-healing [skill: user-interaction]
Scan the response payloads to isolate monitors returning down/offline statuses (e.g., status 0). Request confirmation from the user to launch a targeted self-healing execution.
Depends On: Step 0

### Step 2: diagnose-container [skill: container-manager-mcp]
Locate and inspect the associated container cluster on the target host. Retrieve recent container event log files using `container_manager_mcp` to diagnose crash loops or startup faults.
Depends On: Step 1

### Step 3: portainer-agent
Query the Portainer environment and stack details associated with the down monitor to assess stack-level configurations.
Depends On: Step 1

### Step 4: restore-container [skill: container-manager-mcp]
Trigger service restoration commands. Restart the target container using `docker_restart_container` via `container-manager-mcp` or redeploy the corresponding stack via `portainer-agent`.
Depends On: Step 2, Step 3

### Step 5: verify-monitor-recovery [skill: uptime-kuma-agent]
Verify recovery by pulling the latest status check heartbeats via `uptime_kuma_get_heartbeats` to confirm the monitor transitions back to active (online).
Depends On: Step 4

### Step 6: report-recovery [skill: user-interaction]
Deliver the final uptime status validation report showing the successful self-healing and recovery timeline.
Depends On: Step 5

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Monitor stays down after restart | Root cause is in the app or config | Read the container logs, fix the configuration, and redeploy the stack. |
| Container not found | Wrong host or context | List containers on the correct host with `container_manager_mcp` and choose the right name. |
| Heartbeats show no change | Monitor interval has not elapsed | Wait for the monitor interval and call `uptime_kuma_get_heartbeats` again. |

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — read-monitor-states; Step 1 — confirm-healing; Step 2 — diagnose-container; Step 3 — portainer-agent; Step 4 — restore-container; Step 5 — verify-monitor-recovery; Step 6 — report-recovery

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
