# US-SPECREADY — Spec readiness skills

Owner: universal-skills. Cross-repo IDs: PIPE-READINESS-R001.
Public provenance: the [spec standard](https://github.com/Knuckles-Team/pipelines/blob/main/reference/spec-standard.md) section "Spec readiness".

## Delivery mapping

Component: Skills

## User Scenarios & Testing

### User Story 1 - An agent writes a READY spec (Priority: P1)

An agent author loads `spec-readiness`, follows steps 1 to 8, and hands the result to a different agent running `spec-red-team`, so that the spec reaches READY.

**Acceptance Scenarios**:

1. **Given** a feature request, **When** the agent loads `spec-readiness`, **Then** it runs grounding before it writes any row.
2. **Given** a spec with an open `READY-*` finding, **When** the tasks skill runs, **Then** it refuses and writes no `tasks.md`.

### Edge Cases

- The four earlier spec skills stay retired (`US-CONTENT-R002`); the formula rides on the vendored `speckit-*` skills through overlays.

## Requirements

- **FR-001**: The formula skills and overlays exist. Rows: `US-SPECREADY-R001.1`, `US-SPECREADY-R001.2`, `US-SPECREADY-R001.3`, `US-SPECREADY-R001.4`, `US-SPECREADY-R001.5`.

## Success Criteria

- **SC-001**: Each skill states its steps in the fixed order. Rows: `US-SPECREADY-R001.1`.

## Assumptions

- The vendored spec-kit skills remain the carrier of specify, clarify, tasks and analyze (`US-CONTENT-R002`).

## Why a new spec

Searched `git grep -n "spec-generator\|speckit" -- specs`: `US-CONTENT-R002` owns vendoring and retired the earlier spec skills; no spec owns the readiness formula content.
