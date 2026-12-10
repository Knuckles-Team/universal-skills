# US-DEPLOYMENT-PLANNER — Service placement and deployment blueprints

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/deployment-planner/`
Part: skills.library — Skill library
Depends-on: systems-manager-mcp, tunnel-manager-mcp, container-manager-mcp, portainer-mcp (tools).
Code: `tests/test_deployment_planner.py`

## User Scenarios & Testing

### User Story 1 - Intelligent service placement and deployment strategy (Priority: P1)

A sysadmin needs to plan service placement and deployment for Docker Swarm, Kubernetes, or standalone clusters: hardware discovery, tier classification, placement scoring, deployment blueprints, data-aware migration plans. The workflow discovers hardware, catalogs services, classifies into tiers, scores placements, generates migration plans with volume data handling, and produces golden deployment blueprints.

**Acceptance Scenarios**.

1. **Given** a cluster to plan, **When** the sysadmin loads deployment-planner, **Then** it discovers hardware resources (systems-manager-mcp), catalogs deployed/planned services with resource profiles (container-manager-mcp), classifies services into operational tiers with HA requirements (portainer-mcp), runs placement scoring to find optimal assignments (compute-weighted), generates migration plans including volume data movement, and produces a reusable "golden deployment" blueprint.

### User Story 2 - Enforce deterministic scoring (Priority: P1)

The workflow must produce deterministic, compute-aware placement scores.

**Acceptance Scenarios**.

1. **Given** the same hardware and service profiles, **When** the workflow runs twice, **Then** it produces identical placement scores (deterministic).

## Edge Cases

- Hardware discovery fails: retry with different MCP endpoint.
- Placement scoring has ties: use secondary sort key.
- Migration plan fails: check volume mounts and retry.

## Requirements

- **FR-001**: The workflow invokes 21 steps. Rows: `US-DEPLOYMENT-PLANNER-R001`, `US-DEPLOYMENT-PLANNER-R001.1` to `.21`.
- **FR-002**: The workflow enforces deterministic placement scoring. Rows: `US-DEPLOYMENT-PLANNER-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-DEPLOYMENT-PLANNER-R003`.

## Success Criteria

- **SC-001**: The workflow discovers, catalogs, classifies, scores, and produces blueprints. Rows: `US-DEPLOYMENT-PLANNER-R001.1` through `.21`.
- **SC-002**: Placement scores are deterministic. Rows: `US-DEPLOYMENT-PLANNER-R002`.

## Assumptions

- systems-manager-mcp, tunnel-manager-mcp, container-manager-mcp, portainer-mcp are accessible.
- The cluster has accessible hardware resources and service definitions.

## Why a new spec

No spec owns the deployment-planner skill that performs intelligent service placement and generates deployment blueprints.

## Scope and interfaces

In scope: the deployment-planner skill and its 21 steps.

Out of scope: the individual cluster nodes, the service definitions, the placement scoring algorithm, and the migration plans.
