# US-DOCKER-COMPOSE-OPERATOR — Deploy and monitor Docker Compose/Swarm stacks

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SYSTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/docker-compose-operator/`
Part: skills.library — Skill library
Depends-on: container-manager-mcp (tools).
Code: `tests/test_docker_compose_operator.py`

## User Scanners & Testing

### User Story 1 - Compile, deploy, and monitor Docker Compose/Swarm stacks (Priority: P1)

An operator needs to compile template Compose definitions, resolve environment overlays, deploy/restart Docker containers or Swarm stacks, and monitor operational health.

**Acceptance Scenarios**.

1. **Given** a Compose file and environment, **When** the operator loads docker-compose-operator, ** Then** it compiles the manifest (locates compose file and .env, substitutes variables, validates YAML/registry refs, manifest_valid is true), deploys the stack (cm_compose_operations via container-manager-mcp, deployment_exit_code is 0), and checks health (get_container_logs, active_containers shows running/healthy, health_log_summary has no startup exceptions).

## Edge Cases

- Compose file missing: ask user for path.
- Deployment fails: check logs and retry.
- Health check fails: review logs and adjust config.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-DOCKER-COMPOSE-OPERATOR-R001`, `US-DOCKER-COMPOSE-OPERATOR-R001.1` to `.3`.
- **FR-002**: The workflow validates the manifest before deployment. Rows: `US-DOCKER-COMPOSE-OPERATOR-R002`.
- **FR-003**: The workflow checks operational health after deployment. Rows: `US-DOCKER-COMPOSE-OPERATOR-R003`.

## Success Criteria

- **SC-001**: The workflow compiles, deploys, and monitors health. Rows: `US-DOCKER-COMPOSE-OPERATOR-R001.1` through `.3`.
- **SC-002**: Manifest is validated before deployment. Rows: `US-DOCKER-COMPOSE-OPERATOR-R002`.

## Assumptions

- container-manager-mcp is accessible for compose operations.

## Why a new spec

No spec owns the docker-compose-operator skill that deploys and monitors Docker Compose/Swarm stacks.

## Scope and interfaces

In scope: the docker-compose-operator skill and its three steps.

Out of scope: the individual Compose files, the Docker containers, and the container-manager-mcp server.
