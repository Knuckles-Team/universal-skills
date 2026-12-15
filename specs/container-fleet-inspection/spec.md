# US-CONTAINER-FLEET-INSPECTION — Fleet-wide Docker Compose/Swarm drift audit report

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `HEALTH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/container-fleet-audit/`
Depends-on: docker-compose-drift-detector, document-converter (atomic skills).
Code: `tests/test_container_fleet_audit.py`

## User Scanners & Testing

### User Story 1 - Fleet-wide drift audit with formatted report (Priority: P1)

An infra-health-orchestrator needs to detect drift between the fleet's running Docker Compose/Swarm state and its git configuration across all registered stacks, then render findings as a formatted audit report. This workflow is read-only and does not redeploy.

**Acceptance Scanners**.

1. **Given** a fleet's stack selection and git configuration, ** When** the orchestrator loads container-fleet-audit, ** Then** it collects stack selection and git reference (ls on git config path shows compose file for every selected stack), compares each stack's running state against git (docker-compose-drift-detector, drift_report has one entry per stack, each marked in-sync or drifted), and renders the report (document-converter from drift_report, audit_document opens as Markdown or PDF listing same stacks).

## Edge Cases

- Stack selection empty: ask user for valid stacks.
- Drift detection fails: retry with different git reference.
- Document rendering fails: retry with different format.

## Requirements

- **FR-001**: The workflow invokes three steps across two atomic skills in sequential mode. Rows: `US-CONTAINER-FLEET-INSPECTION-R001`, `US-CONTAINER-FLEET-INSPECTION-R001.1` to `.3`.
- **FR-002**: The workflow enforces read-only: no redeploy. Rows: `US-CONTAINER-FLEET-INSPECTION-R002`.
- **FR-003**: The workflow verifies drift_report covers every selected stack. Rows: `US-CONTAINER-FLEET-INSPECTION-R003`.

## Success Criteria

- **SC-001**: The workflow collects, compares drift, and renders report. Rows: `US-CONTAINER-FLEET-INSPECTION-R001.1` through `.3`.
- **SC-002**: Read-only enforcement: no redeploy. Rows: `US-CONTAINER-FLEET-INSPECTION-R002`.

## Assumptions

- The infra-health-orchestrator agent is available.
- docker-compose-drift-detector and document-converter are accessible.

## Why a new spec

No spec owns the container-fleet-audit skill that performs fleet-wide drift audits.

## Scope and interfaces

In scope: the container-fleet-audit skill and its three steps across two atomic skills.

Out of scope: the individual containers, the docker-compose-drift-detector skill, and the document-converter skill.
