# US-PORTAINER-STACK-TROUBLESHOOTER — Identify and resolve Portainer stack failures

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/portainer-stack-troubleshooter/`
Part: skills.library — Skill library
Depends-on: discovery-agent, deployer-agent, verifier-agent (specialist agents with tools).
Code: `tests/test_portainer_stack_troubleshooter.py`

## User Scenarios & Testing

### User Story 1 - Identify stopped containers in Portainer stacks (Priority: P1)

An infrastructure operator needs to identify stopped or unhealthy containers inside Portainer stacks, aggregate logs, and create a step-by-step resolution plan.

**Acceptance Scenarios**:.

1. **Given** a Portainer deployment, ** When** the operator loads portainer-stack-troubleshooter, ** Then** it retrieves the stack list and all containers (portainer_get_stacks, portainer_list_containers), isolates unhealthy/failed containers, fetches logs (portainer_get_container_logs), proposes stack-level updates or restarts, and persists with graph_write.

### User Story 2 - Enforce triage dashboard (Priority: P1)

Every failed stack must appear in the stack_triage_dashboard.

**Acceptance Scenarios**:.

1. **Given** failed stacks, ** When** the workflow reaches Step 1, ** Then** every failed stack in portainer_stacks appears in stack_triage_dashboard.

## Edge Cases

- No containers found: report and exit.
- User confirms no actions: complete report without remediation.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-PORTAINER-STACK-TROUBLESHOOTER-R001`, `US-PORTAINER-STACK-TROUBLESHOOTER-R001.1` to `.4`.
- **FR-002**: The workflow enforces triage dashboard completeness. Rows: `US-PORTAINER-STACK-TROUBLESHOOTER-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-PORTAINER-STACK-TROUBLESHOOTER-R003`.

## Success Criteria

- **SC-001**: The workflow identifies all stopped/unhealthy containers. Rows: `US-PORTAINER-STACK-TROUBLESHOOTER-R001.1` through `.4`.
- **SC-002**: Every failed stack appears in the triage dashboard. Rows: `US-PORTAINER-STACK-TROUBLESHOOTER-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- portainer-agent and tunnel-manager-mcp are accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the portainer-stack-troubleshooter workflow that identifies and resolves Portainer stack failures.

## Scope and interfaces

In scope: the portainer-stack-troubleshooter workflow skill and its four steps across three specialist agents.

Out of scope: the Portainer API, the Docker daemon, and the graph database.
