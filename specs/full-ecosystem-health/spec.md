# US-FULL-ECOSYSTEM-HEALTH — End-to-end ecosystem health check across all layers

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/full-ecosystem-health/`
Depends-on: intake-agent, processor-agent, validator-agent, report-agent (specialist agents with tools).
Code: `tests/test_full_ecosystem_health.py`

## User Scenarios & Testing

### User Story 1 - Canary workflow validating all infrastructure layers (Priority: P1)

An operations coordinator needs an end-to-end ecosystem health check across containers, system resources, workspace, and observability stack. This is the "canary" workflow that validates all infrastructure layers are operational.

**Acceptance Scenarios**.

1. **Given** an ecosystem to check, **When** the coordinator loads full-ecosystem-health, **Then** it collects system stats (intake_agent, graph_query/nc_files, memory and cpu values returned), lists containers (processor_agent, graph_analyze, each running container reports health status), checks the tracing service (validator_agent, graph_query, health value and recent traces returned), reviews the workspace (report_agent, document_tools, workspace list and configuration returned), and persists results (graph_write, graph_query returns new health nodes).

## Edge Cases

- System stats collection fails: retry with different metrics source.
- Container listing fails: retry with different container manager.
- Tracing-service check fails: note and continue.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-FULL-ECOSYSTEM-HEALTH-R001`, `US-FULL-ECOSYSTEM-HEALTH-R001.1` to `.5`.
- **FR-002**: The workflow covers all infrastructure layers. Rows: `US-FULL-ECOSYSTEM-HEALTH-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-FULL-ECOSYSTEM-HEALTH-R003`.

## Success Criteria

- **SC-001**: The workflow checks system stats, containers, the tracing service, workspace, and persists. Rows: `US-FULL-ECOSYSTEM-HEALTH-R001.1` through `.5`.
- **SC-002**: All infrastructure layers are validated. Rows: `US-FULL-ECOSYSTEM-HEALTH-R002`.

## Assumptions

- The operations-coordinator agent is available.
- graph_query, nc_files, graph_analyze, graph_write, document_tools are accessible.

## Why a new spec

No spec owns the full-ecosystem-health workflow that validates all infrastructure layers.

## Scope and interfaces

In scope: the full-ecosystem-health workflow skill and its five steps across four specialist agents.

Out of scope: the individual system metrics, containers, the tracing service, and the graph database.
