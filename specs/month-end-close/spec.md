# US-MONTH-END-CLOSE — month-end-close

Owner: universal-skills.

## Delivery mapping

Component: `universal_skills/skills/month-end-close/`
Code: `tests/test_month-end-close.py`

## User Scanners & Testing

### User Story 1 - month-end-close (Priority: P1)

Match processor payouts and fees to ledger entries for one period, list
  unmatched items, and prepare the closing checklist without posting. Use when
  preparing a period-end close or reconciliation.

## Edge Cases

- Tool unavailable: check tool availability and retry.
- Execution fails: detect error and retry with correct command.

## Requirements

- **FR-001**: The skill executes its primary capability. Rows: `US-MONTH-END-CLOSE-R001`, `US-MONTH-END-CLOSE-R001.1` to `.31`.
- **FR-002**: The skill produces valid output with error handling. Rows: `US-MONTH-END-CLOSE-R002`.
- **FR-003**: The skill handles failures gracefully. Rows: `US-MONTH-END-CLOSE-R003`.

## Success Criteria

- **SC-001**: The skill performs its primary capability correctly. Rows: `US-MONTH-END-CLOSE-R001.1` through `.31`.
- **SC-002**: Error handling works as documented. Rows: `US-MONTH-END-CLOSE-R002`.

## Assumptions

- Required tools and dependencies are accessible.

## Why a new spec

No spec owned the month-end-close skill.

## Scope and interfaces

In scope: the month-end-close skill and its 5 execution steps.

Out of scope: the individual tools called by the skill.
