# US-SYSTEM-OBSERVABILITY-SWEEP — Cross-system health and resource check

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/system-observability-sweep/`
Depends-on: discovery-agent, deployer-agent, verifier-agent (specialist agents with tools).
Code: `tests/test_system_observability_sweep.py`

## User Scenarios & Testing

### User Story 1 - Combine system metrics with tracing-service observability status (Priority: P1)

An infrastructure operator needs a cross-system health and resource check combining system metrics (memory, CPU, disk) with tracing-service observability status (health, datasets, traces).

**Acceptance Scenarios**.

1. **Given** a host and tracing-service instance, **When** the operator loads system-observability-sweep, **Then** it collects memory/CPU/disk (tun_tm_system), checks tracing-service health and datasets (langfuse-mcp), lists recent traces (langfuse-mcp trace tool), and persists with graph_write as typed nodes and edges.

### User Story 2 - Enforce tracing-service health check (Priority: P1)

The workflow must verify that the tracing-service health endpoint reports OK before proceeding.

**Acceptance Scenarios**.

1. **Given** a tracing-service instance, **When** the workflow reaches Step 1, **Then** it verifies the health endpoint reports OK.
2. **Given** Tracing-service health is not OK, **When** the workflow detects this, **Then** it notes the failure and continues with system metrics only.

## Edge Cases

- System metrics collection fails: retry with different metrics source.
- Tracing-service health endpoint returns error: note and continue.
- No traces found: report and continue.

## Requirements

- **FR-001**: The workflow invokes four steps across three specialist agents. Rows: `US-SYSTEM-OBSERVABILITY-SWEEP-R001`, `US-SYSTEM-OBSERVABILITY-SWEEP-R001.1` to `.4`.
- **FR-002**: The workflow enforces tracing-service health check before proceeding. Rows: `US-SYSTEM-OBSERVABILITY-SWEEP-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-SYSTEM-OBSERVABILITY-SWEEP-R003`.

## Success Criteria

- **SC-001**: The workflow collects system metrics and tracing-service observability data. Rows: `US-SYSTEM-OBSERVABILITY-SWEEP-R001.1` through `.4`.
- **SC-002**: Tracing-service health is verified before trace listing. Rows: `US-SYSTEM-OBSERVABILITY-SWEEP-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- tunnel-manager-mcp and langfuse-mcp are accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the system-observability-sweep workflow that combines system metrics with tracing-service observability.

## Scope and interfaces

In scope: the system-observability-sweep workflow skill and its four steps across three specialist agents.

Out of scope: the system metrics collector, the tracing service, and the graph database.
