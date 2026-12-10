# US-MEDULLA-DEVELOPMENT — Develop inside the medulla Rust engine without sprawl

Owner: universal-skills. Cross-repo IDs: `MEDULLA-HARNESS-CYCLE-R093`, `PIPELINES-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/medulla-development/`
Part: skills.library — Skill library
Depends-on: medulla Cargo workspace (48 member crates), speckit tools, pre-commit gates.
Code: `tests/test_medulla_development.py`

## User Scursors & Testing

### User Story 1 - Develop in medulla Rust engine without creating sprawl (Priority: P1)

An agent developing in the medulla repository needs 12 guardrails to prevent sprawl: a second predicate answering an already-answered question, hand-copied table lists, shared helpers crossing boundaries, etc. The skill must be loaded BEFORE adding a crate, constant, predicate, table list, helper, gate, or second route.

**Acceptance Scenarios**:.

1. **Given** a medulla change, ** When** the developer loads medulla-development, ** Then** the skill loads the 12 guardrails, the authorization model (claims → VerifiedRequestContext → allows_method → dispatch chokepoint), the RBAC/RLS axis, the measured kg:read / RunUdf / policy:export findings, the 48-crate layer model, the dependency-direction rule, the pre-commit gates, the MutationBatch v1 contract, the anti-sprawl checklist, seven failure patterns, and the build/test operating rules.
2. **Given** the workflow output, ** When** the test reads the spec-driven flow, ** Then** it finds the seven-step flow identical to arbora-development.

### User Story 2 - Enforce the anti-sprawl checklist (Priority: P1)

The skill enforces the seven anti-sprawl guardrails: no duplicate predicates, no hand-copied tables, no boundary-crossing helpers, etc.

**Acceptance Scenarios**:.

1. **Given** a new crate addition, ** When** the skill checks against the guardrails, ** Then** it verifies each guardrail before the change is allowed.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares seven failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** a sprawl violation is detected, ** When** the skill detects this, ** Then** it reverts the change and returns to the guardrail checklist.

## Edge Cases

- Sprawl violation: revert and recheck guardrails.

## Requirements

- **FR-001**: The skill loads 12 guardrails before any medulla change. Rows: `US-MEDULLA-DEVELOPMENT-R001`, `US-MEDULLA-DEVELOPMENT-R001.1` to `.7`.
- **FR-002**: The skill enforces the anti-sprawl checklist. Rows: `US-MEDULLA-DEVELOPMENT-R002`.
- **FR-003**: The skill has seven failure recovery cases. Rows: `US-MEDULLA-DEVELOPMENT-R003`, `US-MEDULLA-DEVELOPMENT-R003.1` to `.7`.

## Success Criteria

- **SC-001**: The skill loads all 12 guardrails before any change. Rows: `US-MEDULLA-DEVELOPMENT-R001.1` through `.7`.
- **SC-002**: The anti-sprawl checklist is enforced. Rows: `US-MEDULLA-DEVELOPMENT-R002`.

## Assumptions

- The medulla Cargo workspace (48 member crates) is accessible.
- The speckit tools and pre-commit gates are available.

## Why a new spec

No spec owns the medulla-development skill that guides Rust engine development in the medulla repository without sprawl.

## Scope and interfaces

In scope: the medulla-development skill, its 12 guardrails, authorization model, and seven failure recovery cases.

Out of scope: the medulla Cargo workspace, the individual crates, and the pre-commit gate implementations.
