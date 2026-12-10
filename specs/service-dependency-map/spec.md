# US-SERVICE-DEPENDENCY-MAP — Map full service dependency chain to KG

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/service-dependency-map/`
Part: skills.library — Skill library
Depends-on: discovery-agent, deployer-agent, verifier-agent (specialist agents with tools).
Code: `tests/test_service_dependency_map.py`

## User Scenarios & Testing

### User Story 1 - Map full service dependency chain (Priority: P1)

An infrastructure operator needs to map the full service dependency chain from MCP server to agent package to container to stack to host, creating a queryable dependency graph in the Knowledge Graph.

**Acceptance Scenarios**.

1. **Given** an infrastructure deployment, **When** the operator loads service-dependency-map, **Then** it lists all stacks and containers with labels, inspects containers for Traefik labels/health/dependencies, builds the dependency graph through Arbora, and persists with graph_write, verifying follow-up graph_query returns new nodes linked to existing entities.

### User Story 2 - Enforce typed relationships

The workflow must create typed relationships: DEPLOYED_ON, BELONGS_TO_STACK, RUNS_ON, ROUTES_TO.

**Acceptance Scenarios**.

1. **Given** the dependency graph, **When** the test reads the Steps, **Then** it finds explicit relationship types: DEPLOYED_ON, BELONGS_TO_STACK, RUNS_ON, ROUTES_TO.

## Edge Cases

- No containers found: report and exit.
- graph_write fails: retry with simpler node type.
- graph_query returns no results: retry persist.

## Requirements

- **FR-001**: The workflow invokes four steps across three specialist agents. Rows: `US-SERVICE-DEPENDENCY-MAP-R001`, `US-SERVICE-DEPENDENCY-MAP-R001.1` to `.4`.
- **FR-002**: The workflow enforces typed relationships. Rows: `US-SERVICE-DEPENDENCY-MAP-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-SERVICE-DEPENDENCY-MAP-R003`.

## Success Criteria

- **SC-001**: The workflow maps MCPServer to Container to ContainerStack to HardwareNode. Rows: `US-SERVICE-DEPENDENCY-MAP-R001.1` through `.4`.
- **SC-002**: All relationships are typed. Rows: `US-SERVICE-DEPENDENCY-MAP-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- portainer-agent, container-manager-mcp, tunnel-manager-mcp are accessible.
- arbora graph_write/graph_query is available.

## Why a new spec

No spec owns the service-dependency-map workflow that maps the full service dependency chain.

## Scope and interfaces

In scope: the service-dependency-map workflow skill and its four steps across three specialist agents.

Out of scope: the individual services, the Portainer API, and the graph database.
