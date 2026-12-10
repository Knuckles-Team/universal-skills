# US-AUTOMATED-TEST-RUNNER — Universal automated testing atomic skill

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/automated-test-runner/`
Part: skills.library — Skill library
Depends-on: rep_rm_projects (for bulk workspace operations, dependency tracking, cross-project package orchestration).
Code: `tests/test_automated_test_runner.py`

## User Scenarios & Testing

### User Story 1 - Run automated tests in any project ecosystem (Priority: P1)

A developer or CI pipeline needs to discover the build environment of a target project, execute its automated unit/integration test suites with strict timeouts, and compile execution outcomes into a standardized, rich JSON schema.

**Acceptance Scenarios**:.

1. **Given** a project directory, **When** the automated-test-runner skill loads, **Then** it detects the ecosystem (Python/Node.js/Rust/Go) by inspecting manifest files, selects the matching test runner, executes the test suite under a 300-second timeout, and compiles results into a JSON object with `status`, `metrics`, and `failures`.

2. **Given** the workflow output, **When** the test reads the output section, **Then** it finds the standardized JSON with `status`, `metrics.total` equaling `passed + failed + skipped`, and a `failures` list.

### User Story 2 - Enforce the 300-second timeout (Priority: P1)

The skill must never hang indefinitely. Every test execution is bounded by a 300-second timeout.

**Acceptance Scenarios**:.

1. **Given** a test suite that hangs, **When** the 300-second timeout fires, **Then** the skill reports `status: "ERROR"` with `exit_code: 124` (or the platform's timeout exit code) and the hanging test in the `failures` list.
2. **Given** the skill text, **When** the test checks for timeout enforcement, **Then** it finds "300 second timeout" or "timeout 300" in the execution instructions.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares four failure recovery cases with concrete actions.

**Acceptance Scenarios**:.

1. **Given** no manifest found, **When** the workflow detects this, **Then** it re-runs `ls` on the correct root directory and passes that path to the runner.
2. **Given** status is ERROR with exit 124 (timeout), **When** the workflow detects this, **Then** it re-runs a narrower subset and reports the hanging test.
3. **Given** runner command not found, **When** the workflow detects this, **Then** it installs dependencies from the manifest and re-runs.
4. **Given** totals do not add up, **When** the workflow detects this, **Then** it runs the runner with its verbose or JSON reporter and parses that output.

### User Story 4 - Support multiple project ecosystems (Priority: P2)

The skill supports Python (pytest/unittest), Node.js (npm test/jest/vitest), Rust (cargo test), and Go (go test ./...).

**Acceptance Scenarios**:.

1. **Given** a Python project with pyproject.toml, **When** the skill runs, **Then** it selects `pytest`.
2. **Given** a Node.js project with package.json, **When** the skill runs, **Then** it selects `npm test` or `jest` or `vitest`.
3. **Given** a Rust project with Cargo.toml, **When** the skill runs, **Then** it selects `cargo test`.
4. **Given** a Go project with go.mod, **When** the skill runs, **Then** it selects `go test ./...`.

## Edge Cases

- No manifest found: the recovery re-runs `ls` on the correct root directory.
- Timeout (exit 124): the recovery narrows the test subset.
- Runner command not found: the recovery installs dependencies and re-runs.
- Totals do not add up: the recovery uses verbose/JSON reporter.

## Requirements

- **FR-001**: The skill discovers the project ecosystem by inspecting manifest files. Rows: `US-AUTOMATED-TEST-RUNNER-R001`, `US-AUTOMATED-TEST-RUNNER-R001.1`, `US-AUTOMATED-TEST-RUNNER-R001.2`, `US-AUTOMATED-TEST-RUNNER-R001.3`.
- **FR-002**: The skill enforces a 300-second timeout on all test executions. Rows: `US-AUTOMATED-TEST-RUNNER-R002`.
- **FR-003**: The skill compiles results into a standardized JSON schema with status, metrics, and failures. Rows: `US-AUTOMATED-TEST-RUNNER-R003`.
- **FR-004**: The skill has four failure recovery cases. Rows: `US-AUTOMATED-TEST-RUNNER-R004`, `US-AUTOMATED-TEST-RUNNER-R004.1` to `.4`.

## Success Criteria

- **SC-001**: The skill correctly detects and runs tests for all four ecosystems. Rows: `US-AUTOMATED-TEST-RUNNER-R001.1` through `.3`.
- **SC-002**: The 300-second timeout is always enforced. Rows: `US-AUTOMATED-TEST-RUNNER-R002`.
- **SC-003**: The JSON output has `metrics.total` = `passed + failed + skipped`. Rows: `US-AUTOMATED-TEST-RUNNER-R003`.

## Assumptions

- The target project directory is accessible.
- Test runners (pytest, npm, cargo, go) are available after dependency installation.
- The rep_rm_projects prerequisite is available for bulk workspace operations.

## Why a new spec

No spec owns the automated-test-runner atomic skill that discovers environments, runs test suites with timeouts, and compiles results.

## Scope and interfaces

In scope: the automated-test-runner skill, its three steps, and four failure recovery cases.

Out of scope: the individual project ecosystems, the test runners themselves, and the rep_rm_projects package orchestration system.
