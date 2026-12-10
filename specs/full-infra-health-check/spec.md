# US-FULL-INFRA-HEALTH-CHECK — Consolidated multi-signal fleet health snapshot

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `HEALTH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/full-infra-health-check/`
Part: skills.library — Skill library
Depends-on: hardware-profile-sweep, host-resource-sampler, docker-compose-drift-detector, ssl-expiry-checker, document-converter (atomic skills).
Code: `tests/test_full_infra_health_check.py`

## User Scanners & Testing

### User Story 1 - Consolidate all infrastructure health signals into one report (Priority: P1)

An infra-health-orchestrator needs to run every health-relevant atomic skill — hardware profile, resource utilization, compose drift, and TLS expiry — in parallel across the fleet, then consolidate findings into one formatted report. This workflow is read-only.

**Acceptance Scanners**.

1. **Given** fleet host/stack/endpoint selection and git reference, ** When** the orchestrator loads full-infra-health-check, ** Then** it runs all four health signals in parallel (hardware-profile-sweep, host-resource-sampler, docker-compose-drift-detector, ssl-expiry-checker), consolidates findings into one formatted report (document-converter), and presents the consolidated report (report lists all signals with status).

## Edge Cases

- Hardware profile fails: skip and note.
- Resource sampling fails: skip and note.
- Drift detection fails: skip and note.
- SSL check fails: skip and note.
- Report consolidation fails: retry with different format.

## Requirements

- **FR-001**: The workflow invokes four parallel health signals and one report consolidation. Rows: `US-FULL-INFRA-HEALTH-CHECK-R001`, `US-FULL-INFRA-HEALTH-CHECK-R001.1` to `.5`.
- **FR-002**: The workflow enforces read-only: no redeploy or remediation. Rows: `US-FULL-INFRA-HEALTH-CHECK-R002`.
- **FR-003**: The workflow consolidates all four health signals. Rows: `US-FULL-INFRA-HEALTH-CHECK-R003`.

## Success Criteria

- **SC-001**: The workflow runs all four signals and consolidates into one report. Rows: `US-FULL-INFRA-HEALTH-CHECK-R001.1` through `.5`.
- **SC-002**: Read-only enforcement: no redeploy or remediation. Rows: `US-FULL-INFRA-HEALTH-CHECK-R002`.

## Assumptions

- The infra-health-orchestrator agent is available.
- All four atomic skills and document-converter are accessible.

## Why a new spec

No spec owns the full-infra-health-check skill that consolidates all infrastructure health signals.

## Scope and interfaces

In scope: the full-infra-health-check skill and its four parallel signals plus report consolidation.

Out of scope: the individual health signals, the atomic skills, and the report format.
