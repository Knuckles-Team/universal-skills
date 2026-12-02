# US-SPECKIT-SPECIFY — speckit-specify

Owner: universal-skills.

## Delivery mapping

Component: `universal_skills/skills/speckit-specify/`
Code: `tests/test_speckit-specify.py`

## User Scanners & Testing

### User Story 1 - speckit-specify (Priority: P1)

speckit-specify

## Edge Cases

- Tool unavailable: check tool availability and retry.
- Execution fails: detect error and retry with correct command.

## Requirements

- **FR-001**: The skill executes its primary capability. Rows: `US-SPECKIT-SPECIFY-R001`, `US-SPECKIT-SPECIFY-R001.1` to `.31`.
- **FR-002**: The skill produces valid output with error handling. Rows: `US-SPECKIT-SPECIFY-R002`.
- **FR-003**: The skill handles failures gracefully. Rows: `US-SPECKIT-SPECIFY-R003`.

## Success Criteria

- **SC-001**: The skill performs its primary capability correctly. Rows: `US-SPECKIT-SPECIFY-R001.1` through `.31`.
- **SC-002**: Error handling works as documented. Rows: `US-SPECKIT-SPECIFY-R002`.

## Assumptions

- Required tools and dependencies are accessible.

## Why a new spec

No spec owned the speckit-specify skill.

## Scope and interfaces

In scope: the speckit-specify skill and its 23 execution steps.

Out of scope: the individual tools called by the skill.
