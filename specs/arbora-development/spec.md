# US-ARBORA-DEVELOPMENT — Spec-driven development in Arbora ecosystem repositories

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `ARBORA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/arbora-development/`
Depends-on: speckit-specify, speckit-plan, speckit-tasks, speckit-analyze, sdd-implementer, sdd-full-lifecycle (tools).
Code: `tests/test_arbora_development.py`

## User Scenarios & Testing

### User Story 1 - Develop in an Arbora ecosystem repository from public sources (Priority: P1)

A contributor or coding agent needs to start work in any Arbora ecosystem repository with no prior context. The skill opens the public organization hub, its build-first queue, and the contribution guide. It then boots from the repository's constitution, specifies the feature, plans, tasks, analyzes gaps, implements, and lands via PR.

**Acceptance Scenarios**:.

1. **Given** a target repository and a feature row, **When** the contributor loads arbora-development, **Then** the skill reads the repository's constitution, locates the feature spec, creates a worktree, runs pre-commit, commits with a `Spec:` trailer, and opens a PR with `gh pr create`.
2. **Given** the workflow output, **When** the test reads the implementation steps, **Then** it finds the seven-step Spec-driven flow: read constitution, specify, clarify, plan, tasks, analyze, implement/land.

### User Story 2 - Enforce the "no code without spec" rule (Priority: P1)

The skill never writes code for a row that is not specified.

A maintainer needs this rule, so every change traces to a specified row.

**Acceptance Scenarios**:.

1. **Given** a feature row with no spec directory, **When** the workflow encounters this, **Then** it stops coding and runs `speckit-specify` then `speckit-plan` then `speckit-tasks`.
2. **Given** the delivery contract, **When** the test reads the "A row is delivered when" section, **Then** it finds: fully implemented, wired to entry point, test bindings, gates green.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares four failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:.

1. **Given** no spec directory for the feature, **When** the workflow detects this, **Then** it stops coding and runs the specification flow.
2. **Given** pre-commit fails on changed files, **When** the workflow detects this, **Then** it fixes the code itself (no `noqa` or `type: ignore`) and re-runs pre-commit.
3. **Given** the PR goes DIRTY, **When** the workflow detects this, **Then** it merges `origin/main` and resolves conflicts additively.
4. **Given** a row not delivered after merge, **When** the workflow detects this, **Then** it wires the row to its production entry point and binds the test.

### User Story 4 - Work safely in a worktree (Priority: P2)

The skill enforces safe branching practices: use `git worktree add`, never edit a shared checkout, never `git stash`, never `git add -A`, never force-push.

A contributor shares the checkout with others and needs changes that cannot disturb their work.

**Acceptance Scenarios**:.

1. **Given** the arbora-development skill, **When** it creates a worktree, **Then** it uses `git worktree add <path> -b <branch> origin/main`.
2. **Given** the delivery practice section, **When** the test checks for unsafe practices, **Then** it finds the explicit prohibitions.

## Edge Cases

- No spec directory exists: the recovery stops coding and runs the specification flow.
- Pre-commit fails: the recovery fixes the code (no `noqa`, no `type: ignore`) and re-runs.
- PR goes DIRTY (origin/main moved): the recovery merges origin/main and pushes.
- Row not delivered after merge: the recovery wires the entry point and binds the test.

## Requirements

- **FR-001**: The skill follows the seven-step Spec-driven development flow. Rows: `US-ARBORA-DEVELOPMENT-R001`, `US-ARBORA-DEVELOPMENT-R001.1` to `.7`.
- **FR-002**: The skill enforces "no code without spec". Rows: `US-ARBORA-DEVELOPMENT-R002`.
- **FR-003**: The skill has four failure recovery cases. Rows: `US-ARBORA-DEVELOPMENT-R003`, `US-ARBORA-DEVELOPMENT-R003.1` to `.4`.
- **FR-004**: The skill enforces safe worktree practices. Rows: `US-ARBORA-DEVELOPMENT-R004`.

## Success Criteria

- **SC-001**: The skill follows the seven-step Spec-driven flow. Rows: `US-ARBORA-DEVELOPMENT-R001.1` through `.7`.
- **SC-002**: The skill never writes code for a row without a spec. Rows: `US-ARBORA-DEVELOPMENT-R002`.
- **SC-003**: All four failure recovery cases are present with concrete actions. Rows: `US-ARBORA-DEVELOPMENT-R003.1` through `.4`.

## Assumptions

- The Arbora ecosystem repositories are accessible on GitHub.
- The speckit tools (specify, plan, tasks, analyze) and sdd tools (implement, full-lifecycle) are installed.
- Git worktree operations are supported.
- The gh CLI is available for PR creation and management.

## Why a new spec

No spec owns the arbora-development capability that guides spec-driven development in Arbora ecosystem repositories from public sources.

## Scope and interfaces

In scope: the arbora-development skill, its seven-step Spec-driven flow, delivery contract, and four failure recovery cases.

Out of scope: the individual speckit/sdd tools, the Arbora ecosystem repositories themselves, the organization hub, and the build-first queue.
