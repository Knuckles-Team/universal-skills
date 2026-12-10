# US-TDD-METHODOLOGY — Test-Driven Development methodology

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/tdd-methodology/`
Part: skills.library — Skill library
Depends-on: test runner, TDD cycle (red → green → refactor).
Code: `tests/test_tdd_methodology.py`

## User Scenarios & Testing

### User Story 1 - Follow the TDD red-green-refactor cycle (Priority: P1)

A developer needs to follow the strict TDD cycle: write a failing test, write minimal code to pass, refactor, repeat. Every change starts with a test.

**Acceptance Scenarios**:.

1. **Given** a feature to implement, ** When** the developer invokes tdd-methodology, ** Then** it writes a failing test (red), writes minimal code to pass (green), refactors (refactor), and repeats for each new requirement. The test always runs before the implementation.
2. **Given** the workflow output, ** When** the test reads the skill, ** Then** it finds the TDD cycle: red → green → refactor for every change.

### User Story 2 - Enforce "test before code" (Priority: P1)

The skill must never write code before a failing test exists for that behavior.

**Acceptance Scenarios**:.

1. **Given** any code change, ** When** the skill runs, ** Then** a failing test must exist before the implementation.
2. **Given** the skill text, ** When** the test reads the enforcement rules, ** Then** it finds the explicit "test before code" prohibition.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** the test passes without the implementation, ** When** the skill detects this, ** Then** it sharpens the test until it properly fails.
2. **Given** refactoring breaks a passing test, ** When** the skill detects this, ** Then** it reverts the refactoring step and re-approaches.
3. **Given** the test suite is too slow, ** When** the skill detects this, ** Then** it narrows the test scope to only the relevant behavior.

## Edge Cases

- Test passes without code: sharpen the test.
- Refactoring breaks test: revert and re-approach.
- Slow test suite: narrow scope.

## Requirements

- **FR-001**: The skill follows the TDD red-green-refactor cycle. Rows: `US-TDD-METHODOLOGY-R001`, `US-TDD-METHODOLOGY-R001.1` to `.3`.
- **FR-002**: The skill enforces "test before code". Rows: `US-TDD-METHODOLOGY-R002`.
- **FR-003**: The skill has failure recovery cases. Rows: `US-TDD-METHODOLOGY-R003`.

## Success Criteria

- **SC-001**: Every change starts with a failing test. Rows: `US-TDD-METHODOLOGY-R001.1`.
- **SC-002**: No code is written before a failing test. Rows: `US-TDD-METHODOLOGY-R002`.

## Assumptions

- A test runner is available for the project.
- The codebase supports test-driven development patterns.

## Why a new spec

No spec owns the tdd-methodology capability that enforces test-driven development methodology.

## Scope and interfaces

In scope: the tdd-methodology skill, its three-step cycle, and failure recovery cases.

Out of scope: the specific test runner, the individual tests, and the codebase being developed.
