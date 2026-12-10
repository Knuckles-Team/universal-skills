# US-CONTAINER-HEALTH-CHECK — Full Docker infrastructure health assessment

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/container-health-check/`
Part: skills.library — Skill library
Depends-on: discovery-agent, deployer-agent, verifier-agent, dns-configurator (specialist agents with tools).
Code: `tests/test_container_health_check.py`

## User Scenarios & Testing

### User Story 1 - Assess Docker infrastructure health (Priority: P1)

An infrastructure operator needs a full Docker infrastructure health assessment. The workflow lists containers, images, volumes, networks, retrieves logs from a running container, and persists findings to the KG.

**Acceptance Scenarios**:.

1. **Given** a Docker host, ** When** the infrastructure-operator loads container-health-check, ** Then** it calls discovery-agent (list containers), deployer-agent (list images), verifier-agent (list volumes/networks), dns-configurator (fetch logs), and persists with graph_write in DAG order, returning container, image, volume, network, and log data.

### User Story 2 - Enforce DAG execution with arbora offload (Priority: P1)

The workflow declares execution_mode: parallel and specialist_ids with tool assignments. Steps with no unmet depends_on run in parallel.

**Acceptance Scenarios**:.

1. **Given** arbora reachable, ** When** the workflow runs, ** Then** it offloads to `graph_orchestrate action=execute_workflow` for parallel swarm execution.

## Edge Cases

- A container stops between steps: the recovery re-runs the affected step.
- graph_write fails: the recovery retries with a simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps with specialist agents. Rows: `US-CONTAINER-HEALTH-CHECK-R001`, `US-CONTAINER-HEALTH-CHECK-R001.1` to `.5`.
- **FR-002**: The workflow declares parallel execution_mode and four specialist agents. Rows: `US-CONTAINER-HEALTH-CHECK-R002`.
- **FR-003**: The workflow persists findings to the KG. Rows: `US-CONTAINER-HEALTH-CHECK-R003`.

## Success Criteria

- **SC-001**: The workflow calls all five steps in DAG order. Rows: `US-CONTAINER-HEALTH-CHECK-R001.1` through `.5`.
- **SC-002**: The workflow enforces parallel DAG execution. Rows: `US-CONTAINER-HEALTH-CHECK-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- container-manager-mcp, tun_tm_system, and graph_write tools are accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the container-health-check workflow that assesses Docker infrastructure health.

## Scope and interfaces

In scope: the container-health-check workflow skill and its five steps across four specialist agents.

Out of scope: the Docker daemon, container-manager-mcp, and the graph database.
