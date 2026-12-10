# US-MANUAL-TESTING-ENHANCED — Enhanced manual testing workflows

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/manual-testing-enhanced/`
Part: skills.library — Skill library
Depends-on: curl_explorer, python_executor, ExecutionNotes artifact.
Code: `tests/test_manual_testing_enhanced.py`

## User Scenarios & Testing

### User Story 1 - Run enhanced manual testing with structured logging (Priority: P1)

A tester needs a structured manual testing cycle with baselining, execution logging, diff-based discrepancy detection, and bug reporting. The skill orchestrates the cycle using curl_explorer or python_executor for verification.

**Acceptance Scenarios**:.

1. **Given** a feature to test, ** When** the tester invokes manual-testing-enhanced, ** Then** it baselines the current state with curl, records the baseline in ExecutionNotes, executes each verification step with output logged, compares observations with expected behavior using diff, and reports discrepancies tagged in ExecutionNotes.

### User Story 2 - Enforce structured test logging (Priority: P1)

Every command, output, and exit status must be recorded in ExecutionNotes. Every discrepancy must be tagged as `DISCREPANCY` in the log.

**Acceptance Scenarios**:.

1. **Given** the test cycle, ** When** the skill runs, ** Then** every step is recorded in ExecutionNotes.
2. **Given** the skill output, ** When** the test reads ExecutionNotes, ** Then** it finds `DISCREPANCY` tags and each reported bug includes the exact reproduction command.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares two failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** curl returns connection refused, ** When** the skill detects this, ** Then** it starts the service, confirms with curl, and re-baselines.
2. **Given** baseline differs between runs (state changed), ** When** the skill detects this, ** Then** it resets test data to known state and records a new baseline.

## Edge Cases

- Connection refused: start the service and re-baseline.
- State changed between runs: reset data and record new baseline.

## Requirements

- **FR-001**: The skill follows the four-step manual testing flow. Rows: `US-MANUAL-TESTING-ENHANCED-R001`, `US-MANUAL-TESTING-ENHANCED-R001.1` to `.4`.
- **FR-002**: The skill enforces structured logging in ExecutionNotes. Rows: `US-MANUAL-TESTING-ENHANCED-R002`.
- **FR-003**: The skill has two failure recovery cases. Rows: `US-MANUAL-TESTING-ENHANCED-R003`, `US-MANUAL-TESTING-ENHANCED-R003.1` to `.2`.

## Success Criteria

- **SC-001**: The skill follows all four steps. Rows: `US-MANUAL-TESTING-ENHANCED-R001.1` through `.4`.
- **SC-002**: Every step is logged in ExecutionNotes with DISCREPANCY tags. Rows: `US-MANUAL-TESTING-ENHANCED-R002`.

## Assumptions

- curl_explorer and python_executor are available for verification.
- The ExecutionNotes artifact is accessible.

## Why a new spec

No spec owns the manual-testing-enhanced skill that runs structured manual testing cycles.

## Scope and interfaces

In scope: the manual-testing-enhanced skill, its four steps, and two failure recovery cases.

Out of scope: the specific service being tested, the curl_explorer and python_executor tools, and the test data.
