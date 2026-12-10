# US-BROWSER-TOOLS — Browser automation: agent-browser CLI and Playwright E2E tests

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `WEBDEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/browser-tools/`
Part: skills.library — Skill library
Depends-on: agent-browser CLI, Playwright scripts, bootstrap.sh.
Code: `tests/test_browser_tools.py`

## User Scanners & Testing

### User Story 1 - Automate browser actions and E2E web tests (Priority: P1)

A developer needs two approaches for browser automation: agent-browser CLI for interactive navigation (snapshot-based, works with any live site), and Playwright scripts for automated E2E test suites against local servers.

**Acceptance Scanners**.

1. **Given** a browser automation task, **When** the developer loads browser-tools, ** Then** it chooses the approach (agent-browser CLI for interactive navigation: navigate → snapshot → interact → re-snapshot; Playwright for E2E test suites against local servers), bootstraps the CLI (source bootstrap.sh), and executes the workflow (open, snapshot, fill, click, wait, screenshot).

## Edge Cases

- Bootstrap fails: retry with different pnpm command.
- Playwright install fails: check browser dependencies.
- Navigation fails: check URL and retry.

## Requirements

- **FR-001**: The workflow supports two approaches. Rows: `US-BROWSER-TOOLS-R001`, `US-BROWSER-TOOLS-R001.1` to `.2`.
- **FR-002**: The workflow enforces the navigate → snapshot → interact → re-snapshot pattern. Rows: `US-BROWSER-TOOLS-R002`.
- **FR-003**: The workflow does not use static API fetches (that is web-search/web-crawler). Rows: `US-BROWSER-TOOLS-R003`.

## Success Criteria

- **SC-001**: The workflow uses agent-browser CLI or Playwright scripts. Rows: `US-BROWSER-TOOLS-R001.1` through `.2`.
- **SC-002**: Navigate → snapshot → interact → re-snapshot is enforced. Rows: `US-BROWSER-TOOLS-R002`.

## Assumptions

- agent-browser CLI is bootstrap-able via bootstrap.sh.
- Playwright is installed for E2E testing.

## Why a new spec

No spec owns the browser-tools skill that provides browser automation and E2E testing.

## Scope and interfaces

In scope: the browser-tools skill and its two approaches.

Out of scope: the individual websites, the agent-browser CLI, and the Playwright framework.
