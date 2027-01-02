# US-AGENT-BROWSER — Browser automation CLI for AI agents

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `ARBORA-HARNESS-CYCLE-R093`, `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/agent-browser/`
Depends-on: agent-browser CLI tool, pnpm, Playwright Chromium.
Code: `tests/test_agent_browser.py`

## User Scenarios & Testing

### User Story 1 - Automate browser interactions (Priority: P1)

A user needs to interact with websites — navigate pages, fill forms, click buttons, take screenshots, extract data, test web apps, or automate any browser task. The agent-browser CLI handles these through a navigate → snapshot → interact → re-snapshot pattern.

**Acceptance Scenarios**:

1. **Given** a URL and task, **When** the user invokes agent-browser (after bootstrap), **Then** the browser navigates, snapshots interactive elements, and the user can interact using refs.
2. **Given** a form, **When** the user fills fields and clicks submit, **Then** the workflow re-snapshots and verifies the page state changed.

### User Story 2 - Bootstrap the CLI (Priority: P1)

The agent-browser CLI is not preinstalled. The skill ships bootstrap.sh which installs the CLI via pnpm, ensures Chromium is available, and exports PATH/PNPM_HOME/PLAYWRIGHT_BROWSERS_PATH.

A user needs the CLI installed first, so that a browser task can run at all.

**Acceptance Scenarios**:

1. **Given** the agent-browser skill folder, **When** bootstrap.sh runs, **Then** agent-browser --help prints usage and exits 0.
2. **Given** agent-browser already installed, **When** bootstrap.sh runs again, **Then** it no-ops without error.
3. **Given** no display available (headless), **When** agent-browser runs, **Then** it does not pass --headed and uses headless mode by default.

### User Story 3 - Enforce security and sandbox boundaries (Priority: P1)

The skill enforces TLS verification, sandbox policy, and refuses to retain browser connection credentials.

The user needs these boundaries, so a browser task keeps verification on and retains no connection credential.

**Acceptance Scenarios**:

1. **Given** a private endpoint, **When** the user navigates to it, **Then** the skill resolves the URL and TLS profile from AgentConfig and keeps HTTPS upgrade and certificate verification enabled.
2. **Given** a managed CDP browser, **When** the connection reference is used, **Then** the skill does not retain its address, user-data path, or launch command.
3. **Given** container sandboxing, **When** the browser runs, **Then** Chromium's sandbox is enabled unless the runtime explicitly selects an already-isolated container.

### User Story 4 - Manage daemon lifecycle (Priority: P2)

The skill declares daemon hygiene practices: use `agent-browser close --all` to reset, never use `pkill -f agent-browser`.

A user needs a safe reset, so a stale daemon does not end the shell session.

**Acceptance Scenarios**:

1. **Given** a stale daemon, **When** the user encounters "Multiple targets" error, **Then** the recovery is to run `agent-browser close --all`.
2. **Given** a shell session, **When** a user runs pkill -f agent-browser, **Then** the skill explicitly warns against this pattern and explains exit 144.
3. **Given** a pre-launched Chromium, **When** it needs to be killed, **Then** the skill recommends killing by --user-data-dir path instead of pkill.

### User Story 5 - Recover from common failures (Priority: P2)

The skill declares four failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:

1. **Given** "agent-browser: command not found", **When** the skill encounters this, **Then** the recovery is to run bootstrap.sh from the skill folder.
2. **Given** "Multiple targets are not supported in headless mode", **When** the skill encounters this, **Then** the recovery is to run agent-browser close --all.
3. **Given** an unknown ref after a click or fill, **When** the skill encounters this, **Then** the recovery is to run agent-browser snapshot -i again and use the new refs.
4. **Given** a shell session with exit 144, **When** the skill encounters this, **Then** the recovery is to never use pkill -f agent-browser and use close --all instead.

## Edge Cases

- A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs.
- A container environment where sandboxing is required: the policy-owned browser profile handles this.
- A headless server without a display: the skill uses headless mode by default.
- A shell session that matches the agent-browser process with pkill: the skill warns against this.

## Requirements

- **FR-001**: The skill requires bootstrap.sh and invokes agent-browser with navigation, snapshot, interaction, and capture commands. Rows: `US-AGENT-BROWSER-R001`, `US-AGENT-BROWSER-R001.1` to `.6`.
- **FR-002**: The skill enforces security (TLS, sandbox, credential isolation). Rows: `US-AGENT-BROWSER-R002`.
- **FR-003**: The skill declares daemon hygiene practices. Rows: `US-AGENT-BROWSER-R003`.
- **FR-004**: The skill has four failure recovery cases. Rows: `US-AGENT-BROWSER-R004`, `US-AGENT-BROWSER-R004.1` to `.4`.

## Success Criteria

- **SC-001**: The skill invokes all six step commands in the navigate → snapshot → interact → capture pattern. Rows: `US-AGENT-BROWSER-R001.1` through `.6`.
- **SC-002**: The skill enforces TLS and sandbox boundaries. Rows: `US-AGENT-BROWSER-R002`.
- **SC-003**: All four failure recovery cases are present with concrete actions. Rows: `US-AGENT-BROWSER-R004.1` through `.4`.

## Assumptions

- The agent-browser CLI tool is available via pnpm after bootstrap.
- Playwright Chromium is available or installable.
- The deployment's AgentConfig is available for TLS, MCP, and sandbox policy.

## Why a new spec

No spec owns the agent-browser capability that automates browser interactions through a CLI tool.

## Scope and interfaces

In scope: the agent-browser skill, its bootstrap.sh, the six automation steps, daemon hygiene, and four failure recovery cases.

Out of scope: the Playwright library internals, Chromium browser implementation, the pnpm package manager, and external website content.
