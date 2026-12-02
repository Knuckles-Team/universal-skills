# US-SDD-FULL-LIFECYCLE — sdd-full-lifecycle

Owner: universal-skills.

## Delivery mapping

Component: `universal_skills/skills/sdd-full-lifecycle/`
Code: `tests/test_sdd-full-lifecycle.py`

## User Scanners & Testing

### User Story 1 - sdd-full-lifecycle (Priority: P1)

Compose intake, tracked Spec Kit specification, task planning, verification,
  implementation, and testing for an approved change with a supplied design plan.

## Edge Cases

- Tool unavailable: check tool availability and retry.
- Execution fails: detect error and retry with correct command.

## Requirements

- **FR-001**: The skill executes its primary capability. Rows: `US-SDD-FULL-LIFECYCLE-R001`, `US-SDD-FULL-LIFECYCLE-R001.1` to `.31`.
- **FR-002**: The skill produces valid output with error handling. Rows: `US-SDD-FULL-LIFECYCLE-R002`.
- **FR-003**: The skill handles failures gracefully. Rows: `US-SDD-FULL-LIFECYCLE-R003`.

## Success Criteria

- **SC-001**: The skill performs its primary capability correctly. Rows: `US-SDD-FULL-LIFECYCLE-R001.1` through `.31`.
- **SC-002**: Error handling works as documented. Rows: `US-SDD-FULL-LIFECYCLE-R002`.

## Assumptions

- Required tools and dependencies are accessible.

## Why a new spec

No spec owned the sdd-full-lifecycle skill.

## Scope and interfaces

In scope: the sdd-full-lifecycle skill and its 6 execution steps.

Out of scope: the individual tools called by the skill.
