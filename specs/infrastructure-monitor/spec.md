# US-INFRASTRUCTURE-MONITOR — Continuous infrastructure health monitoring (Cron)

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `MERISTEM-ORCH-R001`, `ARBORA-HARNESS-PLUGINS-R001.2`.

## Delivery mapping

Component: `universal_skills/skills/infrastructure-monitor/`
Depends-on: portainer, langfuse, systems_manager, technitium_dns, graph_write (tools).
Code: `tests/test_infrastructure_monitor.py`

## User Scenarios & Testing

### User Story 1 - Monitor trading service infrastructure health (Priority: P1)

A risk/compliance officer needs continuous health monitoring for trading services, running every 15 minutes. The workflow checks container health, error traces, system resources, DNS resolution, persists to KG, and proactively discovers new metrics.

**Acceptance Scenarios**:.

1. **Given** the infrastructure-monitor is deployed, **When** the cron triggers every 15 minutes, **Then** it calls portainer (container health), langfuse (error traces), systems_manager (resources), technitium_dns (DNS check), graph_write (KG persistence), and discover (anomaly detection) in DAG order, and returns a HealthSnapshot node in the KG.

2. **Given** the workflow output, **When** the test reads the output section, **Then** it finds a HealthSnapshot node persisted in the KG with container health, error traces, resource readings, and DNS resolution status.

### User Story 2 - Enforce single-concurrent execution (Priority: P1)

The workflow declares `max_concurrent: 1` and `cron: 0,15,30,45`. No two runs should overlap.

The officer needs one run at a time, so overlapping runs do not distort the health record.

**Acceptance Scenarios**:.

1. **Given** a previous run takes longer than 15 minutes, **When** the next cron fires, **Then** the workflow checks for overlap, raises its timeout or reduces the scope of that check, and alerts the operator.

### User Story 3 - Recover from common failures (Priority: P2)

The workflow declares four failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:.

1. **Given** portainer_list_containers errors or times out, **When** the workflow detects this, **Then** it confirms the portainer MCP server is reachable, records the check as failed in the HealthSnapshot, and alerts.
2. **Given** langfuse_trace_list returns nothing for every run, **When** the workflow detects this, **Then** it queries without the tag filter to confirm the trace service answers, and flags the missing tag.
3. **Given** graph_write is rejected, **When** the workflow detects this, **Then** it runs the steps natively without delegation and stores the snapshot once graph_write succeeds.
4. **Given** a cron run overlaps the previous one, **When** the workflow detects this, **Then** it checks the previous run's slow step and raises its timeout.

### User Story 4 - Run as a parallel DAG with arbora offload (Priority: P2)

Steps 1-4 run in parallel; Step 5 (KG persistence) depends on all of them; Step 6 (discover) runs after.

The person who runs it needs a declared step order with or without arbora, so results do not depend on where it runs.

**Acceptance Scenarios**:.

1. **Given** arbora reachable, **When** the workflow runs, **Then** it offloads to `graph_orchestrate action=execute_workflow`.
2. **Given** arbora not reachable, **When** the workflow runs natively, **Then** Steps 1-4 run in parallel, Step 5 runs after all complete, Step 6 runs after Step 5.

## Edge Cases

- Portainer MCP server unreachable: the recovery confirms reachability, records failure, and alerts.
- The trace service returns no record with the finance tag: the recovery queries without the tag filter.
- graph_write rejected: the recovery runs natively and stores once graph_write succeeds.
- Cron overlap: the recovery checks the previous run's slow step and raises timeout.

## Requirements

- **FR-001**: The workflow invokes six steps with monitoring tools. Rows: `US-INFRASTRUCTURE-MONITOR-R001`, `US-INFRASTRUCTURE-MONITOR-R001.1` to `.6`.
- **FR-002**: The workflow enforces single-concurrent cron execution (max_concurrent: 1). Rows: `US-INFRASTRUCTURE-MONITOR-R002`.
- **FR-003**: The workflow has four failure recovery cases. Rows: `US-INFRASTRUCTURE-MONITOR-R003`, `US-INFRASTRUCTURE-MONITOR-R003.1` to `.4`.
- **FR-004**: The workflow runs on a cron schedule (0,15,30,45). Rows: `US-INFRASTRUCTURE-MONITOR-R004`.

## Success Criteria

- **SC-001**: The workflow calls all six monitoring steps in the correct DAG order. Rows: `US-INFRASTRUCTURE-MONITOR-R001.1` through `.6`.
- **SC-002**: The workflow enforces max_concurrent: 1 cron execution. Rows: `US-INFRASTRUCTURE-MONITOR-R002`.
- **SC-003**: All four failure recovery cases are present. Rows: `US-INFRASTRUCTURE-MONITOR-R003.1` through `.4`.

## Assumptions

- The risk_compliance_officer agent is available to run this workflow.
- All monitoring tools are available: portainer, langfuse, systems_manager, technitium_dns.
- The arbora graph_orchestrate interface is available for parallel execution.
- Trading service containers are managed by Portainer.

## Why a new spec

No spec owns the infrastructure-monitor workflow that continuously monitors trading service health on a 15-minute cron schedule.

## Scope and interfaces

In scope: the infrastructure-monitor workflow skill and its six monitoring steps.

Out of scope: the container MCP server, the trace service, the container daemon, the graph database, and the operating system's systems_manager.
