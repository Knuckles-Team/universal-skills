# US-AGENT-WORKFLOWS — Manage, dispatch, and orchestrate agents via agent-manager CLI

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `AGENT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/agent-workflows/`
Depends-on: agent-manager CLI (scripts/main.py), A2A client (scripts/a2a_client.py).
Code: `tests/test_agent_workflows.py`

## User Scenarios & Testing

### User Story 1 - Manage agent runtimes, heartbeats, and A2A communication (Priority: P1)

An operator needs to manage, dispatch, and orchestrate other agents: control runtimes, heartbeats, states, and lifecycles via the agent-manager CLI, and communicate with A2A-compatible agents via JSON-RPC.

**Acceptance Scenarios**.

1. **Given** an agent management task, **When** the operator loads agent-workflows, ** Then** it manages runtimes (python scripts/main.py list/heartbeat start/status, returns agent list/heartbeat confirmation/status), schedules periodic tasks (scripts/main.py schedule <agent_name> <cron_expr>), and communicates with other agents (a2a_client.py: agent-card.json discovery, JSON-RPC message sending, task queue monitoring, result polling/SSE).

## Edge Cases

- Agent not found: list available agents and retry.
- A2A connection fails: check agent-card.json and retry.
- Task scheduling fails: validate cron expression and retry.

## Requirements

- **FR-001**: The workflow invokes three tool groups: manager CLI, A2A client, scheduler. Rows: `US-AGENT-WORKFLOWS-R001`, `US-AGENT-WORKFLOWS-R001.1` to `.5`.
- **FR-002**: The workflow enforces agent-card.json discovery before A2A communication. Rows: `US-AGENT-WORKFLOWS-R002`.
- **FR-003**: The workflow supports task queue monitoring and result polling/SSE. The A2A client sends `blocking: false` with an `Idempotency-Key`, polls until the task ends or a time limit passes, and reads the reply from the artifacts or the history. It takes a bearer token from an environment variable or a file, never from an argument, and sends it only over verified TLS or to the same machine. Rows: `US-AGENT-WORKFLOWS-R003`.

## Success Criteria

- **SC-001**: The workflow manages runtimes, heartbeats, schedules, and communicates. Rows: `US-AGENT-WORKFLOWS-R001.1` through `.5`.
- **SC-002**: Agent-card.json discovery is enforced before A2A communication. Rows: `US-AGENT-WORKFLOWS-R002`.

## Assumptions

- The agent-manager CLI and A2A client scripts are available.
- Target agents are running and discoverable.

## Why a new spec

No spec owns the agent-workflows skill that manages and orchestrates agent runtimes and A2A communication.

## Scope and interfaces

In scope: the agent-workflows skill and its manager CLI + A2A client tools.

Out of scope: the individual agents, the JSON-RPC protocol, and the A2A-compatible agents.
