# US-SPECKIT-CHECKLIST — Generate custom requirements quality checklists

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/speckit-checklist/`
Part: skills.library — Skill library
Depends-on: spec.md, plan.md (from speckit-specify and speckit-plan).
Code: `tests/test_speckit_checklist.py`

## User Scenarios & Testing

### User Story 1 - Generate requirements quality checklists (Priority: P1)

A reviewer needs a custom checklist that tests the requirements quality (not the code). The checklist is a unit test suite for requirements writing — testing completeness, clarity, consistency, and edge case coverage of requirements in a domain.

**Acceptance Scenarios**:.

1. **Given** a feature spec, ** When** the reviewer runs speckit-checklist, ** Then** it generates checklist items like "Are accessibility requirements defined?" (coverage), "Is 'prominent display' quantified?" (clarity), "Are hover state requirements consistent?" (consistency), "Does the spec define error handling?" (edge cases).
2. **Given** the generated checklist, ** When** the test reads it, ** Then** every item tests requirements quality, not code implementation.

### User Story 2 - Enforce requirements-quality-only focus (Priority: P1)

Checklists must NOT test code behavior ("Verify the button clicks correctly"), only requirements quality.

**Acceptance Scenarios**:.

1. **Given** a generated checklist, ** When** the test reads each item, ** Then** no item tests code behavior.
2. **Given** the skill text, ** When** the test checks, ** Then** it finds the CRITICAL CONCEPT that checklists are unit tests for requirements writing.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** the spec is too short for meaningful checklists, ** When** the skill detects this, ** Then** it generates minimal checklist items and notes the spec's brevity.
2. **Given** a domain-specific checklist is impossible without domain knowledge, ** When** the skill detects this, ** Then** it generates generic quality items and asks the reviewer to add domain-specific ones.

## Edge Cases

- Short spec: generate minimal checklist, note brevity.
- Unknown domain: generate generic quality items.

## Requirements

- **FR-001**: The skill generates checklists testing requirements quality. Rows: `US-SPECKIT-CHECKLIST-R001`, `US-SPECKIT-CHECKLIST-R001.1` to `.4`.
- **FR-002**: The skill enforces requirements-quality-only focus. Rows: `US-SPECKIT-CHECKLIST-R002`.
- **FR-003**: The skill has failure recovery cases. Rows: `US-SPECKIT-CHECKLIST-R003`.

## Success Criteria

- **SC-001**: Every checklist item tests requirements quality. Rows: `US-SPECKIT-CHECKLIST-R001.1` through `.4`.
- **SC-002**: No item tests code behavior. Rows: `US-SPECKIT-CHECKLIST-R002`.

## Assumptions

- The feature spec and plan are available from speckit-specify and speckit-plan.
- The reviewer can assess requirements quality.

## Why a new spec

No spec owns the speckit-checklist capability that generates requirements quality checklists.

## Scope and interfaces

In scope: the speckit-checklist skill, its generation process, and the requirements-quality-only constraint.

Out of scope: the individual specs being checked, the reviewer, and the specific requirements domain.
