# US-PRE-MORTEM — Stress-test plans using Gary Klein's prospective hindsight technique

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `PRODUCT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/pre-mortem/`
Part: skills.library — Skill library
Depends-on: plan file, workspace tools (ls, grep).
Code: `tests/test_pre_mortem.py`

## User Scanners & Testing

### User Story 1 - Time-travel to a failed future and reverse-engineer failure modes (Priority: P1)

A product strategist needs Gary Klein's and Daniel Kahneman's 30-year-old prospective hindsight technique: time-travel 6 months into the future when the plan is dead, reverse-engineer failure modes, spawn parallel investigators, synthesize revised plans/checklists.

**Acceptance Scanners**.

1. **Given** a plan, ** When** the strategist loads pre-mortem, ** Then** it gathers plan context (ls, grep -n "goal" <plan-file>, scope/audience/stack/success criteria identified or asked one at a time), time-travels to 6 months in the future (states "the project has completely failed"), reverse-engineers why (spawn parallel investigators for each failure mode), and synthesizes early warning signs, revised plan, and pre-launch checklist.

## User Scanners & Testing

### Pre-Mortem Steps

1. Gather plan context (ls, grep -n "goal" <plan-file>, scope/audience/stack/success criteria identified or asked one at a time).
2. State the future failure scenario (time-travel 6 months, project failed completely).
3. Spawn parallel investigators for each failure mode.
4. Synthesize early warning signs, revised plan, and pre-launch checklist.

## Edge Cases

- Plan file missing: ask user for plan context.
- Investigation incomplete: ask user to provide more context.
- Checklist synthesis fails: note and continue.

## Requirements

- **FR-001**: The workflow enforces one question at a time for plan context. Rows: `US-PRE-MORTEM-R001`, `US-PRE-MORTEM-R001.1` to `.1`.
- **FR-002**: The workflow enforces time-travel to a 6-month-future failure scenario. Rows: `US-PRE-MORTEM-R002`.
- **FR-003**: The workflow spawns parallel investigators for failure modes. Rows: `US-PRE-MORTEM-R003`.

## Success Criteria

- **SC-001**: The workflow gathers context, time-travels, investigates, and synthesizes. Rows: `US-PRE-MORTEM-R001.1` through `.1`.
- **SC-002**: One question at a time for plan context. Rows: `US-PRE-MORTEM-R001`.

## Assumptions

- The plan file and workspace tools are available.

## Why a new spec

No spec owns the pre-mortem skill that stress-tests plans using Gary Klein's prospective hindsight.

## Scope and interfaces

In scope: the pre-mortem skill and its four steps.

Out of scope: the individual plans, the investigation results, and the checklists.
