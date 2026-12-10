# US-DOCKER-COMPOSE-DRIFT — Detect drift and redeploy after operator confirmation

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `HEALTH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/docker-compose-drift/`
Part: skills.library — Skill library
Depends-on: docker-compose-drift-detector, docker-compose-operator (atomic skills).
Code: `tests/test_docker_compose_drift.py`

## User Scanners & Testing

### User Story 1 - Detect drift, confirm remediation, and redeploy (Priority: P1)

An infra-health-orchestrator needs to detect drift between a host's running Docker Compose/Swarm state and its git configuration, then compile and redeploy the declared configuration where the operator confirms remediation. Never redeploys without the drift report as evidence.

**Acceptance Scanners**.

1. **Given** a target host/stack and git reference, ** When** the orchestrator loads docker-compose-drift, ** Then** it detects drift (docker-compose-drift-detector, drift_report contains drift_detected and severity value), and remediates confirmed drift (docker-compose-operator with drift_report after operator confirmation, remediation_result reports status SUCCESS, rerunning docker-compose-drift-detector shows drift_detected false).

## Edge Cases

- Drift detection fails: retry with different git reference.
- Operator confirms nothing to fix: report and exit.
- Remediation fails: check logs and retry.

## Requirements

- **FR-001**: The workflow invokes two steps across two atomic skills in sequential mode. Rows: `US-DOCKER-COMPOSE-DRIFT-R001`, `US-DOCKER-COMPOSE-DRIFT-R001.1` to `.2`.
- **FR-002**: The workflow enforces operator confirmation before redeploy. Rows: `US-DOCKER-COMPOSE-DRIFT-R002`.
- **FR-003**: The workflow verifies drift is resolved after remediation. Rows: `US-DOCKER-COMPOSE-DRIFT-R003`.

## Success Criteria

- **SC-001**: The workflow detects drift and remediates after confirmation. Rows: `US-DOCKER-COMPOSE-DRIFT-R001.1` through `.2`.
- **SC-002**: Operator confirmation required before redeploy. Rows: `US-DOCKER-COMPOSE-DRIFT-R002`.

## Assumptions

- The infra-health-orchestrator agent is available.
- docker-compose-drift-detector and docker-compose-operator are accessible.

## Why a new spec

No spec owns the docker-compose-drift skill that detects drift and redeploy after operator confirmation.

## Scope and interfaces

In scope: the docker-compose-drift skill and its two steps across two atomic skills.

Out of scope: the individual containers, the docker-compose-drift-detector skill, and the docker-compose-operator skill.
