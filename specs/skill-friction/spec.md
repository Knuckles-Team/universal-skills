# US-SKILL-FRICTION — File friction reports about misleading skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/skill-friction/`
Part: skills.library — Skill library
Depends-on: skills.friction.report (MCP operation).
Code: `tests/test_skill_friction.py`

## User Scenarios & Testing

### User Story 1 - File friction reports about skill failures (Priority: P1)

An agent that used a skill which misled them or cost them effort needs to file a friction report. One report holds one friction. The report never blocks the task.

**Acceptance Scenarios**:.

1. **Given** a skill failure, ** When** the agent calls skill-friction, ** Then** it records what was tried, what was expected, and what happened. It adds the fix when known, calls skills.friction.report with the skill ref and version, gets a report id, and continues the task without waiting for the report.
2. **Given** the workflow output, ** When** the test reads the goal section, ** Then** it finds the four-step flow: record → add fix → report → continue.

### User Story 2 - Enforce one report per friction (Priority: P1)

A report never holds more than one friction. Each report references exactly one skill step.

**Acceptance Scenarios**:.

1. **Given** multiple skill failures, ** When** the agent reports, ** Then** it files separate reports for each, one per report.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** skills.friction.report fails, ** When** the agent detects this, ** Then** it notes the failure and continues the task.
2. **Given** the skill ref is unknown, ** When** the agent detects this, ** Then** it uses the skill name from context and notes the uncertainty.
3. **Given** the version is unknown, ** When** the agent detects this, ** Then** it uses "latest" as the version.

## Edge Cases

- Report operation fails: note and continue.
- Skill ref unknown: use name from context.
- Version unknown: use "latest".

## Requirements

- **FR-001**: The skill follows the four-step reporting flow. Rows: `US-SKILL-FRICTION-R001`, `US-SKILL-FRICTION-R001.1` to `.4`.
- **FR-002**: The skill enforces one report per friction. Rows: `US-SKILL-FRICTION-R002`.
- **FR-003**: The report never blocks the task. Rows: `US-SKILL-FRICTION-R003`.
- **FR-004**: The skill has failure recovery cases. Rows: `US-SKILL-FRICTION-R004`.

## Success Criteria

- **SC-001**: The skill follows all four steps. Rows: `US-SKILL-FRICTION-R001.1` through `.4`.
- **SC-002**: Each report holds exactly one friction. Rows: `US-SKILL-FRICTION-R002`.

## Assumptions

- The skills.friction.report MCP operation is available.
- The skill ref and version are accessible from context.

## Why a new spec

No spec owns the skill-friction capability that files friction reports about misleading skills.

## Scope and interfaces

In scope: the skill-friction skill, its four-step flow, and one-report-per-friction enforcement.

Out of scope: the skills.friction.report MCP operation, the skill being reported on, and the report review process.
