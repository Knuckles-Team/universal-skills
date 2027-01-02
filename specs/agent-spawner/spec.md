# US-AGENT-SPAWNER — Isolated delegated agent spawner

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `ARBORA-HARNESS-CYCLE-R093`, `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/agent-spawner/`
Depends-on: AgentConfig model, MCP, TLS, skills catalogs.
Code: `tests/test_agent_spawner.py`

## User Scenarios & Testing

### User Story 1 - Spawn an isolated delegated agent (Priority: P1)

A user needs one temporary isolated agent to perform a bounded task without mutating the parent agent. The agent-spawn skill reads configuration from AgentConfig and uses deployment-neutral TLS and MCP isolation.

**Acceptance Scenarios**:

1. **Given** a bounded prompt, **When** the user runs `python scripts/spawn_agent.py --prompt "<task>"`, **Then** the child agent runs in isolation, exits 0, and prints a result.
2. **Given** a specific provider and model, **When** the user runs with `--provider <provider> --model-id <id>`, **Then** the child agent uses that provider/model and does not report an unknown model.

### User Story 2 - Enforce security boundaries (Priority: P1)

The agent-spawn skill uses strict tool guards, MCP isolation, and emits no sensitive details. Retired flags (API keys, base URLs, dotenv paths) are rejected.

The user needs these boundaries, so a child run reveals no sensitive detail.

**Acceptance Scenarios**:

1. **Given** the agent-spawn skill, **When** a user passes a retired flag (API key, base URL, dotenv path), **Then** the skill rejects it with an error.
2. **Given** a child agent run, **When** the child completes, **Then** it emits no prompt, name, path, or endpoint details.
3. **Given** the skill text, **When** the test checks for credential handling, **Then** it finds no credential arguments — credentials come from AgentConfig/XDG configuration.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares three failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:

1. **Given** an unknown provider or model, **When** the child fails, **Then** the recovery picks an id from the AgentConfig catalog or omits the flags.
2. **Given** an unrecognized argument error, **When** the child fails, **Then** the recovery removes retired flags and configures credentials through AgentConfig and XDG.
3. **Given** no MCP tools available, **When** the child fails, **Then** the recovery sets MCP_CONFIG or MCP_URL in AgentConfig and re-runs.

## Edge Cases

- The parent agent's context is isolated — the child cannot see the parent's state.
- A child agent that fails to connect to MCP: the recovery sets MCP_CONFIG and re-runs.
- A child agent that exits non-zero: the parent reports the failure without exposing child details.

## Requirements

- **FR-001**: The skill invokes spawn_agent.py with bounded prompts and AgentConfig. Rows: `US-AGENT-SPAWNER-R001`, `US-AGENT-SPAWNER-R001.1`, `US-AGENT-SPAWNER-R001.2`, `US-AGENT-SPAWNER-R001.3`.
- **FR-002**: The skill enforces security boundaries (no credentials in args, MCP isolation, no sensitive output). Rows: `US-AGENT-SPAWNER-R002`.
- **FR-003**: The skill has three failure recovery cases. Rows: `US-AGENT-SPAWNER-R003`, `US-AGENT-SPAWNER-R003.1` to `.3`.

## Success Criteria

- **SC-001**: The skill invokes spawn_agent.py with --prompt and --provider options. Rows: `US-AGENT-SPAWNER-R001.1` through `.3`.
- **SC-002**: No credentials are passed as arguments. Rows: `US-AGENT-SPAWNER-R002`.
- **SC-003**: All three failure recovery cases are present with concrete actions. Rows: `US-AGENT-SPAWNER-R003.1` through `.3`.

## Assumptions

- AgentConfig is available and configured with CHAT_MODELS, MCP_CONFIG, and TLS policy.
- The deployment's model catalog is accessible.
- The child agent uses strict tool guards and MCP isolation by default.

## Why a new spec

No spec owns the agent-spawn capability that runs isolated delegated agents from AgentConfig.

## Scope and interfaces

In scope: the agent-spawn skill, its spawn_agent.py script, and the three failure recovery cases.

Out of scope: the child agent implementations, the MCP server implementations, the TLS certificate management, and the AgentConfig configuration system.
