# US-SPECKIT-CLARIFY — Identify underspecified areas in feature specs

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/speckit-clarify/`
Part: skills.library — Skill library
Depends-on: spec.md (current feature spec), .specify/extensions.yml (hook config).
Code: `tests/test_speckit_clarify.py`

## User Scenarios & Testing

### User Story 1 - Clarify underspecified areas in feature specs (Priority: P1)

A developer needs to identify underspecified areas in the current feature spec by asking up to 5 highly targeted clarification questions and encoding answers back into the spec. Use when a spec holds ambiguities or [NEEDS CLARIFICATION] markers.

**Acceptance Scenarios**:.

1. **Given** a feature spec with ambiguities, ** When** the developer runs speckit-clarify, ** Then** it pre-executes any hooks from .specify/extensions.yml, reads the spec, asks up to 5 targeted questions, encodes answers back into the spec, and resolves every [NEEDS CLARIFICATION] marker.

### User Story 2 - Enforce the 5-question limit and extension hook order (Priority: P1)

The skill must ask at most 5 questions, check extension hooks before clarifying, and handle invalid extensions.yml gracefully.

**Acceptance Scenarios**:.

1. **Given** .specify/extensions.yml exists, ** When** the skill runs, ** Then** it reads the hooks.before_clarify section, filters out disabled hooks, skips hooks with conditions, and outputs optional/pre-hook status before asking questions.
2. **Given** invalid extensions.yml, ** When** the skill reads it, ** Then** it reports the parser error, skips the hooks, and continues normally.
3. **Given** 5 or more clarification needs, ** When** the skill runs, ** Then** it prioritizes the 5 most impactful questions.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** a hook has no condition and is executable, ** When** the hook fails, ** Then** it notes the optional/mandatory status and continues.
2. **Given** no [NEEDS CLARIFICATION] markers exist, ** When** the skill detects this, ** Then** it still asks 5 targeted questions about ambiguities.
3. **Given** the user is AFK, ** When** the skill detects this, ** Then** it proceeds with its best ranking without blocking.

## Edge Cases

- Hook with no condition: treat as executable.
- No markers: still ask 5 ambiguity questions.
- User AFK: proceed without blocking.

## Requirements

- **FR-001**: The skill asks up to 5 clarification questions. Rows: `US-SPECKIT-CLARIFY-R001`, `US-SPECKIT-CLARIFY-R001.1` to `.5`.
- **FR-002**: The skill pre-executes extension hooks before clarifying. Rows: `US-SPECKIT-CLARIFY-R002`.
- **FR-003**: The skill handles invalid extensions.yml gracefully. Rows: `US-SPECKIT-CLARIFY-R003`.
- **FR-004**: The skill has failure recovery cases. Rows: `US-SPECKIT-CLARIFY-R004`.

## Success Criteria

- **SC-001**: At most 5 questions are asked. Rows: `US-SPECKIT-CLARIFY-R001.5`.
- **SC-002**: Extension hooks are executed before questions. Rows: `US-SPECKIT-CLARIFY-R002`.

## Assumptions

- The feature spec is at .specify/features/<spec-id>/spec.md.
- .specify/extensions.yml exists or may not exist.

## Why a new spec

No spec owns the speckit-clarify capability that identifies underspecified areas in feature specs.

## Scope and interfaces

In scope: the speckit-clarify skill, its 5-question limit, extension hook integration, and failure recovery cases.

Out of scope: the individual specs being clarified, the extension hooks, and the questions asked.
