# US-SPECKIT-IMPLEMENT — Implement and land Spec Kit work

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/speckit-implement/`
Part: skills.library — Skill library
Depends-on: plan.md, tasks.md, Spec Kit tools, pre-commit, gh CLI.
Code: `tests/test_speckit_implement.py`

## User Scenarios & Testing

### User Story 1 - Implement and land Spec Kit tasks with delivery contract (Priority: P1)

A developer needs to implement Spec Kit tasks, run tests, commit with a Spec: trailer, and land via PR. The skill enforces the delivery contract: each row is delivered when fully implemented, wired to an entry point, tests pass and are bound, and gates verify.

**Acceptance Scenarios**:.

1. **Given** a spec with tasks.md, ** When** the implementer runs speckit-implement, ** Then** it implements rows in dependency order, binds tests to rows, runs pre-commit on changed files, commits with a Spec: trailer, opens a PR with gh pr create, and enables landing with gh pr merge --auto --merge.
2. **Given** the workflow output, ** When** the test reads the delivery contract, ** Then** it finds: fully implemented, wired to entry point, test bindings, gates green.

### User Story 2 - Enforce the delivery contract (Priority: P1)

A row is only delivered when: fully implemented per the row spec, wired to a production entry point, every test passes and is bound, and all gates verify green.

**Acceptance Scenarios**:.

1. **Given** a completed row, ** When** the implementer verifies delivery, ** Then** all four contract conditions are met.
2. **Given** a row not wired to an entry point, ** When** the implementer checks, ** Then** it wires the entry point before marking delivered.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** pre-commit fails, ** When** the implementer detects this, ** Then** it fixes the code (no noqa, no type:ignore) and re-runs pre-commit.
2. **Given** PR goes DIRTY, ** When** the implementer detects this, ** Then** it merges origin/main, resolves conflicts, and pushes.
3. **Given** tests fail for a row, ** When** the implementer detects this, ** Then** it fixes the code, re-runs tests, and only marks the row [X] after passing.

## Edge Cases

- Pre-commit fails: fix code, re-run.
- PR goes DIRTY: merge origin/main, resolve conflicts.
- Tests fail: fix and re-run, only mark [X] after passing.

## Requirements

- **FR-001**: The skill implements and lands Spec Kit tasks with the delivery contract. Rows: `US-SPECKIT-IMPLEENTER-R001`, `US-SPECKIT-IMPLEENTER-R001.1` to `.7`.
- **FR-002**: The skill enforces the four-part delivery contract. Rows: `US-SPECKIT-IMPLEENTER-R002`.
- **FR-003**: The skill has failure recovery cases. Rows: `US-SPECKIT-IMPLEENTER-R003`.

## Success Criteria

- **SC-001**: The skill implements tasks in dependency order. Rows: `US-SPECKIT-IMPLEENTER-R001.1` through `.7`.
- **SC-002**: All four delivery contract conditions are met. Rows: `US-SPECKIT-IMPLEENTER-R002`.

## Assumptions

- The Spec Kit tools (speckit-tasks, etc.) are available.
- The gh CLI is available for PR management.
- Git worktree operations are supported.

## Why a new spec

No spec owns the speckit-implement capability that implements and lands Spec Kit work with the delivery contract.

## Scope and interfaces

In scope: the speckit-implement skill, its seven-step flow, delivery contract, and failure recovery cases.

Out of scope: the individual tasks, the specific specs, the gh CLI, and the pre-commit gate implementations.
