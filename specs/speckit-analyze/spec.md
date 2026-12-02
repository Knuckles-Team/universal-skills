# US-SPECKIT-ANALYZE — speckit-analyze

Owner: universal-skills.

## Delivery mapping

Component: `universal_skills/skills/speckit-analyze/`
Code: `tests/test_speckit-analyze.py`

## User Scanners & Testing

### User Story 1 - speckit-analyze (Priority: P1)

speckit-analyze

## Edge Cases

- Tool unavailable: check tool availability and retry.
- Execution fails: detect error and retry with correct command.

## Requirements

- **FR-001**: The skill executes its primary capability. Rows: `US-SPECKIT-ANALYZE-R001`, `US-SPECKIT-ANALYZE-R001.1` to `.31`.
- **FR-002**: The skill produces valid output with error handling. Rows: `US-SPECKIT-ANALYZE-R002`.
- **FR-003**: The skill handles failures gracefully. Rows: `US-SPECKIT-ANALYZE-R003`.

## Success Criteria

- **SC-001**: The skill performs its primary capability correctly. Rows: `US-SPECKIT-ANALYZE-R001.1` through `.31`.
- **SC-002**: Error handling works as documented. Rows: `US-SPECKIT-ANALYZE-R002`.

## Assumptions

- Required tools and dependencies are accessible.

## Why a new spec

No spec owned the speckit-analyze skill.

## Scope and interfaces

In scope: the speckit-analyze skill and its 5 execution steps.

Out of scope: the individual tools called by the skill.
