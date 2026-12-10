# US-SPECREADY — Spec readiness skills

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPE-READINESS-R001`.
Public provenance: the [spec standard](https://github.com/Knuckles-Team/pipelines/blob/main/reference/spec-standard.md) section "Spec readiness".

## Delivery mapping

Component: `universal_skills/skills/spec-red-team/`, `universal_skills/overlays/speckit-plan/`

Code: `tests/test_spec_red_team.py`

## User Scenarios & Testing

### User Story 1 - A reviewer attacks a spec before it is READY (Priority: P1)

A reviewer who did not write a spec must run readiness step 9. The reviewer wants one skill that lists each attack and the closure format. Then every finding closes by a row or a decision, and the gate accepts the review.

**Acceptance Scenarios**:

1. **Given** a non-author reviewer, **When** it loads `spec-red-team`, **Then** the skill names six attacks and the closure format.
2. **Given** a finished review, **When** `pipelines-hook spec-standard` runs in blocking mode, **Then** it prints no `READY-REVIEW-` finding for that directory.

### User Story 2 - An author writes a spec by the readiness formula (Priority: P1)

An author plans a spec with the `speckit-plan` skill. The author wants the plan step to state the nine readiness steps. Then the spec reaches READY without a second authoring skill.

**Acceptance Scenarios**:

1. **Given** the `speckit-plan` skill, **When** an author reads it, **Then** it lists the nine formula steps in order.
2. **Given** a spec with no Phase 0 unknowns, **When** the author follows `speckit-plan`, **Then** the author still writes `research.md`.

### Edge Cases

- The author asks to review its own spec: the skill stops at step 1. Another agent must do the review.
- A reviewer finds nothing: the skill requires an `R-1` that states the checks. The row it concerns closes it.
- A finding needs a judgement, not a text fix: the reviewer records `D-n` under `## Decisions` and closes with it.

## Requirements

- **FR-001**: The `spec-red-team` skill states the independent review of readiness step 9. Rows: `US-SPECREADY-R001`.
- **FR-002**: The `speckit-plan` skill states the readiness formula for authors. Rows: `US-SPECREADY-R002`.
- **FR-003**: The `speckit-specify` and `speckit-tasks` skills call the spec generator instead of describing the format. Rows: `US-SPECREADY-R003`.

## Success Criteria

- **SC-001**: The skill names all six attacks, the four contradiction scopes and both closure forms. Rows: `US-SPECREADY-R001`.
- **SC-002**: The plan step lists all nine formula steps and requires `research.md` for every spec. Rows: `US-SPECREADY-R002`.

## Assumptions

- The gate `pipelines-hook spec-standard` checks what these skills teach (`PIPE-READINESS-R001`). This repository does not run it automatically yet, so the reviewer runs it by hand.
- An agent harness can start a second agent as the reviewer.

## Why a new spec

Searched `git grep -n "readiness\|red-team\|Grounding" -- specs universal_skills` in this repository. No spec or skill owned the review of readiness step 9. The vendored spec-kit skills (`US-CONTENT-R002.9`) cover specify, plan, tasks and analysis, but none states the readiness formula. Authoring guidance therefore extends the existing `speckit-plan` overlay instead of adding a skill. The pipelines spec `PIPE-READINESS` cites this spec as the owner of the authoring and review skills.

## Scope and interfaces

In scope: the `spec-red-team` skill and the readiness section of the `speckit-plan` overlay.

Out of scope: the gate itself (`PIPE-READINESS` in pipelines) and the text of the spec standard.
