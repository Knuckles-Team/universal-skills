# US-AGENT-WORKFLOWS-SUBAGENT-DRIVEN-DEVELOPMENT — Dispatch subagents per task with two-stage review

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `AGENT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/agent-workflows-subagent-driven-development/`
Part: skills.library — Skill library
Depends-on: subagent dispatch, spec compliance review, code quality review.
Code: `tests/test_agent_workflows_subagent_driven_development.py`

## User Scanners & Testing

### User Story 1 - Execute implementation plan with two-stage review per task (Priority: P1)

An implementer needs to execute an implementation plan by dispatching a fresh subagent per task, with two-stage review after each: spec compliance review first, then code quality review.

**Acceptance Scenarios**.

1. **Given** an implementation plan with independent tasks, **When** the implementer loads subagent-driven-development, ** Then** it dispatches a fresh subagent per task (spec compliance review → code quality review), and iterates through all tasks in the plan.

## Edge Cases

- Task is not independent: fall back to manual execution or parallel session.
- Spec compliance fails: revise the spec and retry.
- Code quality fails: revise the code and retry.

## Requirements

- **FR-001**: The workflow invokes one step per task with two-stage review. Rows: `US-AGENT-WORKFLOWS-SUBAGENT-DRIVEN-DEVELOPMENT-R001`, `US-AGENT-WORKFLOWS-SUBAGENT-DRIVEN-DEVELOPMENT-R001.1` to `.6`.
- **FR-002**: The workflow enforces two-stage review (spec then quality). Rows: `US-AGENT-WORKFLOWS-SUBAGENT-DRIVEN-DEVELOPMENT-R002`.
- **FR-003**: The workflow dispatches fresh subagents per task. Rows: `US-AGENT-WORKFLOWS-SUBAGENT-DRIVEN-DEVELOPMENT-R003`.

## Success Criteria

- **SC-001**: The workflow dispatches, reviews spec, and reviews quality. Rows: `US-AGENT-WORKFLOWS-SUBAGENT-DRIVEN-DEVELOPMENT-R001.1` through `.6`.
- **SC-002**: Two-stage review is enforced (spec then quality). Rows: `US-AGENT-WORKFLOWS-SUBAGENT-DRIVEN-DEVELOPMENT-R002`.

## Assumptions

- The implementation plan has mostly independent tasks.
- Fresh subagents can be dispatched within the current session.

## Why a new spec

No spec owns the subagent-driven-development skill that executes implementation plans with two-stage review.

## Scope and interfaces

In scope: the subagent-driven-development skill and its two-stage review per task.

Out of scope: the individual tasks, the subagents, and the implementation plan.
