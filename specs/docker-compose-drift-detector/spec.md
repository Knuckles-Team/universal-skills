# US-DOCKER-COMPOSE-DRIFT-DETECTOR — Detect Docker Compose/Swarm configuration drift

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SYSTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/docker-compose-drift-detector/`
Part: skills.library — Skill library
Depends-on: container-manager-mcp (tools).
Code: `tests/test_docker_compose_drift_detector.py`

## User Scenarios & Testing

### User Story 1 - Detect image, environment, and scale drift between running containers and templates (Priority: P1)

An operator needs to compare running Docker container/Swarm service configurations against git-tracked Compose/YAML templates: detect IMAGE_DRIFT, ENV_DRIFT, or SCALE_DRIFT with severity classification.

**Acceptance Scenarios**.

1. **Given** a set of containers/services to check, **When** the operator loads docker-compose-drift-detector, ** Then** it retrieves the running topology (container-manager-mcp list_containers, active_containers with image/env/mounts/replicas), diffs against reference templates (scans for docker-compose.yml or stack files, compares resolved values), and classifies drift (IMAGE_DRIFT/ENV_DRIFT/SCALE_DRIFT with severity NONE/LOW/MEDIUM/HIGH and drift_summary).

## Edge Cases

- Container not running: skip and note.
- Template not found: skip and note.
- Diff comparison fails: retry with different template path.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-DOCKER-COMPOSE-DRIFT-DETECTOR-R001`, `US-DOCKER-COMPOSE-DRIFT-DETECTOR-R001.1` to `.3`.
- **FR-002**: The workflow classifies drift as IMAGE_DRIFT, ENV_DRIFT, or SCALE_DRIFT. Rows: `US-DOCKER-COMPOSE-DRIFT-DETECTOR-R002`.
- **FR-003**: The workflow assigns severity levels (NONE/LOW/MEDIUM/HIGH). Rows: `US-DOCKER-COMPOSE-DRIFT-DETECTOR-R003`.

## Success Criteria

- **SC-001**: The workflow retrieves topology, diffs templates, and classifies drift. Rows: `US-DOCKER-COMPOSE-DRIFT-DETECTOR-R001.1` through `.3`.
- **SC-002**: Drift is classified with severity. Rows: `US-DOCKER-COMPOSE-DRIFT-DETECTOR-R002`.

## Assumptions

- container-manager-mcp is accessible for listing containers.

## Why a new spec

No spec owns the docker-compose-drift-detector skill that detects Docker configuration drift.

## Scope and interfaces

In scope: the docker-compose-drift-detector skill and its three steps.

Out of scope: the individual Docker containers, the templates, and the container-manager-mcp server.
