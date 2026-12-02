# US-SPECKIT-TASKS — speckit-tasks

Owner: universal-skills.

## Delivery mapping

Component: `universal_skills/skills/speckit-tasks/`
Code: `tests/test_speckit-tasks.py`

## User Scanners & Testing

### User Story 1 - speckit-tasks (Priority: P1)

speckit-tasks

## Edge Cases

- Tool unavailable: check tool availability and retry.
- Execution fails: detect error and retry with correct command.

## Requirements

- **FR-001**: The skill executes its primary capability. Rows: `US-SPECKIT-TASKS-R001`, `US-SPECKIT-TASKS-R001.1` to `.31`.
- **FR-002**: The skill produces valid output with error handling. Rows: `US-SPECKIT-TASKS-R002`.
- **FR-003**: The skill handles failures gracefully. Rows: `US-SPECKIT-TASKS-R003`.

## Success Criteria

- **SC-001**: The skill performs its primary capability correctly. Rows: `US-SPECKIT-TASKS-R001.1` through `.31`.
- **SC-002**: Error handling works as documented. Rows: `US-SPECKIT-TASKS-R002`.

## Assumptions

- Required tools and dependencies are accessible.

## Why a new spec

No spec owned the speckit-tasks skill.

## Scope and interfaces

In scope: the speckit-tasks skill and its 18 execution steps.

Out of scope: the individual tools called by the skill.
