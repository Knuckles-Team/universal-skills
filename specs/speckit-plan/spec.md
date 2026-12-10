# US-SPECKIT-PLAN — Create plan.md for a feature

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/speckit-plan/`
Part: skills.library — Skill library
Depends-on: spec.md, .specify/templates/plan-template.md.
Code: `tests/test_speckit_plan.py`

## User Scenarios & Testing

### User Story 1 - Create a plan from the template (Priority: P1)

A developer needs a plan.md from .specify/templates/plan-template.md, including Build contract, Production caller chain, and Cross-repo seams.

**Acceptance Scenarios**:.

1. **Given** a feature spec, ** When** the developer runs speckit-plan, ** Then** it creates plan.md with all three required sections (Build contract, Production caller chain, Cross-repo seams) following the template structure.

### User Story 2 - Enforce template completeness (Priority: P1)

The plan must include all three required sections and follow the template structure exactly.

**Acceptance Scenarios**:.

1. **Given** the generated plan.md, ** When** the test reads it, ** Then** it finds all three sections with adequate content.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** the template is absent, ** When** the skill detects this, ** Then** it generates a plan from first principles with all three required sections.
2. **Given** cross-repo seams are ambiguous, ** When** the skill detects this, ** Then** it lists the ambiguity and asks for clarification.
3. **Given** a row has no clear entry point, ** When** the skill detects this, ** Then** it notes the ambiguity in the plan.

## Edge Cases

- Template absent: generate from first principles.
- Ambiguous cross-repo seams: list and ask for clarification.
- No clear entry point: note in plan.

## Requirements

- **FR-001**: The skill creates plan.md from the template. Rows: `US-SPECKIT-PLAN-R001`, `US-SPECKIT-PLAN-R001.1` to `.3`.
- **FR-002**: The plan includes all three required sections. Rows: `US-SPECKIT-PLAN-R002`.
- **FR-003**: The skill has failure recovery cases. Rows: `US-SPECKIT-PLAN-R003`.

## Success Criteria

- **SC-001**: The plan follows the template structure. Rows: `US-SPECKIT-PLAN-R001.1` through `.3`.
- **SC-002**: All three sections are present and complete. Rows: `US-SPECKIT-PLAN-R002`.

## Assumptions

- .specify/templates/plan-template.md exists.
- The feature spec is available.

## Why a new spec

No spec owns the speckit-plan capability that creates a plan for a feature from the template.

## Scope and interfaces

In scope: the speckit-plan skill, its template-based flow, and failure recovery cases.

Out of scope: the plan template, the individual features, and the cross-repo seam definitions.
