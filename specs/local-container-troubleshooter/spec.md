# US-LOCAL-CONTAINER-TROUBLESHOOTER — Scan local containers and remediate failures

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/local-container-troubleshooter/`
Part: skills.library — Skill library
Depends-on: discovery-agent, deployer-agent, verifier-agent, dns-configurator (specialist agents with tools).
Code: `tests/test_local_container_troubleshooter.py`

## User Scenarios & Testing

### User Story 1 - Scan local containers and design remediation (Priority: P1)

An infrastructure operator needs to scan local containers, pull crash logs, and design remediation steps to resolve failures using container-manager-mcp.

**Acceptance Scenarios**:.

1. **Given** local Docker containers (running and stopped), ** When** the operator loads local-container-troubleshooter, ** Then** it scans all containers (cm_container_operations list_containers), filters stopped/unhealthy containers (with user confirmation), fetches logs (get_container_logs), checks compose state (ps), fuses logs into a remediation plan, and persists with graph_write.

### User Story 2 - Enforce user confirmation for container selection (Priority: P1)

The workflow must ask the user to confirm which containers to remediate before taking action.

**Acceptance Scenarios**:.

1. **Given** stopped or unhealthy containers, ** When** the workflow reaches Step 1, ** Then** it presents the filtered list to the user and records selected_containers after user confirmation.

## Edge Cases

- No containers found: report and exit.
- User confirms no containers: report and exit.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes six steps. Rows: `US-LOCAL-CONTAINER-TROUBLESHOOTER-R001`, `US-LOCAL-CONTAINER-TROUBLESHOOTER-R001.1` to `.6`.
- **FR-002**: The workflow enforces user confirmation for container selection. Rows: `US-LOCAL-CONTAINER-TROUBLESHOOTER-R002`.
- **FR-003**: The workflow persists the remediation plan to the KG. Rows: `US-LOCAL-CONTAINER-TROUBLESHOOTER-R003`.

## Success Criteria

- **SC-001**: The workflow scans all containers, fetches logs, and creates a remediation plan. Rows: `US-LOCAL-CONTAINER-TROUBLESHOOTER-R001.1` through `.6`.
- **SC-002**: User confirmation is obtained before remediation. Rows: `US-LOCAL-CONTAINER-TROUBLESHOOTER-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- container-manager-mcp (cm_container_operations, cm_compose_operations) is accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the local-container-troubleshooter workflow that scans local containers and designs remediation steps.

## Scope and interfaces

In scope: the local-container-troubleshooter workflow skill and its six steps across four specialist agents.

Out of scope: the Docker/Podman daemon, container-manager-mcp, and the graph database.
