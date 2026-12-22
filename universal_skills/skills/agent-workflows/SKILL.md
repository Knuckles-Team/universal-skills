---
name: agent-workflows
description: >-
  Consolidated skill for managing, dispatching, and orchestrating other agents via
  the agent-manager CLI, as well as workflows for A2A communication,
  orchestration, and parallel subagent dispatch.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '7e5b16c3ab7cd1135c681957ee57cb6d1bfdfebb9457ef5922eef22337454d7f'
  version: '1.9.0'
  author: Knuckles-Team
  domain: agent-tools
  skill_type: skill
  tags: [agents, a2a, subagents, multi-agent, parallel, orchestration, manager, protocol, network]
---
# Agent Workflows & Orchestration

## Overview
This skill consolidates tools and methodologies for managing agents, dispatching subagents, and direct Agent-to-Agent (A2A) communication via JSON-RPC.

## Capabilities/Tools

### 1. Agent Manager CLI (`scripts/main.py`)
This script enables controlling other independent agents running in the ecosystem. It manages runtimes, heartbeats, states, and lifecycles.

```bash
# List all running agents
python scripts/main.py list

# Start an agent heartbeat
python scripts/main.py heartbeat start <agent_name>

# Check the status of agent runtimes
python scripts/main.py status

# Schedule a task to run periodically
python scripts/main.py schedule <agent_name> "cron_expression"
```

### 2. A2A Client (`scripts/a2a_client.py`)
This tool allows the agent to act as a client and communicate with other A2A-compatible agents. It handles agent discovery (`agent-card.json`), message sending (JSON-RPC), task queue monitoring, and result polling or streaming (SSE).

**Usage:**
Run the script with the target agent's explicitly provided URL or the target agent's Name (from `AGENTS.md`), along with your query and the desired action.

**Available Actions:**
- `chat` (default): Send a message without waiting (`blocking: false`), then poll the task until it ends. `--max-wait` limits the wait (default 600 seconds); without a result the script exits with status 1.
- `get-card`: Retrieve and display the agent's full capability card.
- `list-tasks`: Monitor the agent's active task queue.

**Sign in:** An agent that needs a sign-in takes a bearer token. Set `A2A_BEARER_TOKEN`, or set `A2A_BEARER_TOKEN_FILE` to the path of a file that holds the token. The file is read again for each request, so a token that is renewed during a long task is used. There is no command-line option, because other processes can read a command line. The script sends the token only over `https` with certificate verification, or to this machine. Set the token of one agent only for the call to that agent.

**Examples:**
```bash
# 1. Ask an agent to search the web (polling)
python scripts/a2a_client.py \
  --agent-name SearchMaster \
  --action chat \
  --query "Can you search the latest news about the United States?"

# 2. Ask an agent and stream real-time updates (SSE)
python scripts/a2a_client.py \
  --url https://agent.example.test/a2a/ \
  --action chat \
  --stream \
  --query "Explain quantum mechanics in 1 line."

# 3. View the Agent Card capabilities
python scripts/a2a_client.py --agent-name SearchMaster --action get-card

# 4. Monitor the Agent's Task Queue
python scripts/a2a_client.py --url https://agent.example.test/a2a/ --action list-tasks

# For private endpoints, resolve the URL and verified CA profile through AgentConfig.
```

---

### A2A JSON-RPC Endpoint Reference

All requests are sent as `POST` to the agent's A2A base URL with `Content-Type: application/json`. The `id`, `jsonrpc: "2.0"`, and `method` fields are always required in the request envelope.

#### Agent Discovery (HTTP GET — not JSON-RPC)

| Endpoint | Method | Description |
|---|---|---|
| `GET /.well-known/agent-card.json` | n/a | Retrieve the agent's capability card (name, skills, supported operations) |

---

#### Message Operations

| JSON-RPC Method | Request Type | Response Type | Description |
|---|---|---|---|
| `message/send` | `SendMessageRequest` | `SendMessageResponse` → `Task \| Message` | Send a message; returns a Task or immediate Message reply |
| `message/stream` | `StreamMessageRequest` | `StreamMessageResponse` (SSE) → `Task \| Message \| TaskStatusUpdateEvent \| TaskArtifactUpdateEvent` | Stream a message; server sends SSE events until completion |

**`message/send` payload shape:**
```json
{
  "jsonrpc": "2.0",
  "method": "message/send",
  "id": "<uuid>",
  "params": {
    "message": {
      "kind": "message",
      "role": "user",
      "parts": [{ "kind": "text", "text": "<your query>" }],
      "messageId": "<uuid>"
    },
    "configuration": { "blocking": false }
  }
}
```

Send an `Idempotency-Key` header with a value of your own for each message; some agents require it. With `blocking: false` the agent answers with the task at once, and the reply is read with `tasks/get`, usually from `artifacts`. An agent may refuse a send that waits.

**`message/stream` payload shape** — same as `message/send` but set `Accept: text/event-stream`. The server responds with SSE lines (`data: {...}`), ending with `[DONE]`.

---

#### Task Operations

| JSON-RPC Method | Request Type | Response/Error Type | Description |
|---|---|---|---|
| `tasks/get` | `GetTaskRequest` | `GetTaskResponse` → `Task` / `TaskNotFoundError` | Fetch the current state and history of a task by ID |
| `tasks/cancel` | `CancelTaskRequest` | `CancelTaskResponse` → `Task` / `TaskNotCancelableError \| TaskNotFoundError` | Cancel an in-progress task |
| `tasks/resubscribe` | `ResubscribeTaskRequest` | SSE stream of `TaskStatusUpdateEvent \| TaskArtifactUpdateEvent` | Re-attach an SSE stream to an already-running task (reconnect after drop) |

**`tasks/get` payload shape:**
```json
{
  "jsonrpc": "2.0",
  "method": "tasks/get",
  "id": "<uuid>",
  "params": { "id": "<task_id>" }
}
```

**`tasks/cancel` payload shape:**
```json
{
  "jsonrpc": "2.0",
  "method": "tasks/cancel",
  "id": "<uuid>",
  "params": { "id": "<task_id>" }
}
```

**`tasks/resubscribe` payload shape** — sends `TaskIdParams` (`{ "id": "<task_id>" }`), set `Accept: text/event-stream`.

---

#### Push Notification Operations

> [!NOTE]
> Push notification endpoints are optional. Agents that do not support them will return `PushNotificationNotSupportedError` (`-32003`).

| JSON-RPC Method | Request Type | Response/Error Type | Description |
|---|---|---|---|
| `tasks/pushNotification/set` | `SetTaskPushNotificationRequest` | `SetTaskPushNotificationResponse` → `TaskPushNotificationConfig` / `PushNotificationNotSupportedError` | Register a webhook/push URL to receive task status updates |
| `tasks/pushNotification/get` | `GetTaskPushNotificationRequest` | `GetTaskPushNotificationResponse` → `TaskPushNotificationConfig` / `PushNotificationNotSupportedError` | Retrieve the current push notification config for a task |
| `tasks/pushNotificationConfig/list` | `ListTaskPushNotificationConfigRequest` | `TaskPushNotificationConfig[]` / `PushNotificationNotSupportedError` | List all push notification configs (supports pagination via `ListTaskPushNotificationConfigParams`) |
| `tasks/pushNotificationConfig/delete` | `DeleteTaskPushNotificationConfigRequest` | `{}` / `PushNotificationNotSupportedError` | Delete a push notification config by its ID |

**`tasks/pushNotification/set` payload shape:**
```json
{
  "jsonrpc": "2.0",
  "method": "tasks/pushNotification/set",
  "id": "<uuid>",
  "params": {
    "taskId": "<task_id>",
    "pushNotificationConfig": {
      "url": "https://my-receiver.example.com/webhook",
      "token": "<optional_auth_token>"
    }
  }
}
```

---

#### JSON-RPC Error Code Reference

| Code | Type | Meaning |
|---|---|---|
| `-32700` | `JSONParseError` | Invalid JSON payload |
| `-32600` | `InvalidRequestError` | Request payload validation error |
| `-32601` | `MethodNotFoundError` | Method not found / not implemented by this agent |
| `-32602` | `InvalidParamsError` | Invalid parameters |
| `-32603` | `InternalError` | Internal server error |
| `-32001` | `TaskNotFoundError` | The requested task ID does not exist |
| `-32002` | `TaskNotCancelableError` | Task exists but is in a terminal state and cannot be cancelled |
| `-32003` | `PushNotificationNotSupportedError` | This agent does not support push notifications |
| `-32004` | `UnsupportedOperationError` | This operation is not supported by this agent |
| `-32005` | `ContentTypeNotSupportedError` | Incompatible content types between client and server |
| `-32006` | `InvalidAgentResponseError` | The agent produced a response that violates the A2A schema |

---

#### Response Envelope

All non-streaming responses follow this JSON-RPC 2.0 envelope:
```json
{
  "jsonrpc": "2.0",
  "id": "<echoed_request_id>",
  "result": { ... },
  "error": { "code": -32001, "message": "Task not found", "data": null }
}
```
Only one of `result` or `error` will be present. Always check for `"error"` before reading `"result"`.

<!-- spec:begin -->
## Goal

Consolidated skill for managing, dispatching, and orchestrating other agents via the agent-manager CLI, as well as workflows for A2A communication, orchestration, and parallel subagent dispatch.

## Steps

1. Inspect the running agents with `python scripts/main.py list`.
   - Run: `python scripts/main.py list`
   - Verify: The target agent name appears in the output.
2. Check runtime health with `python scripts/main.py status`.
   - Run: `python scripts/main.py status`
   - Verify: The target agent is reported as running.
3. Discover the agent's capabilities with `python scripts/a2a_client.py --agent-name <name> --action get-card`.
   - Run: `python scripts/a2a_client.py --agent-name <name> --action get-card`
   - Verify: The printed card lists the skills you need.
4. Send the task with `python scripts/a2a_client.py --agent-name <name> --action chat --query "<task>"`.
   - Run: `python scripts/a2a_client.py --agent-name <name> --action chat --query "<task>"`
   - Verify: The response contains a `result` and no `error` object.
5. For long tasks, monitor with `python scripts/a2a_client.py --agent-name <name> --action list-tasks`.
   - Run: `python scripts/a2a_client.py --agent-name <name> --action list-tasks`
   - Verify: The task reaches a completed state before you use its output.

## Outputs

- The task reaches a completed state before you use its output.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The target agent name appears in the output | Run `python scripts/main.py list`, then pass the explicit `--url` of the agent instead of `--agent-name`. |
| Step 2 fails | The check did not hold: The target agent is reported as running | Run `python scripts/main.py list`, then pass the explicit `--url` of the agent instead of `--agent-name`. |
| Step 3 fails | The check did not hold: The printed card lists the skills you need | Run `python scripts/main.py list`, then pass the explicit `--url` of the agent instead of `--agent-name`. |
| Step 4 fails | The check did not hold: The response contains a `result` and no `error` object | Re-run `--action list-tasks` to get the current task ids and poll with the correct one. |
| Step 5 fails | The check did not hold: The task reaches a completed state before you use its output | Run `python scripts/main.py list`, then pass the explicit `--url` of the agent instead of `--agent-name`. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Agent name not found | Name is not in `AGENTS.md` or the agent is not running | Run `python scripts/main.py list`, then pass the explicit `--url` of the agent instead of `--agent-name`. |
| JSON-RPC error -32001 "Task not found" | Task id is wrong or expired | Re-run `--action list-tasks` to get the current task ids and poll with the correct one. |
| TLS or connection error on a private endpoint | CA bundle or URL not resolved through AgentConfig | Resolve the URL and verified CA profile from AgentConfig and retry, never disable certificate verification. |
| Heartbeat will not start | Agent runtime stopped | Run `python scripts/main.py status`, start the agent, then `python scripts/main.py heartbeat start <agent_name>`. |

## Workflows

### 3. A2A & Subagent Methodologies (`docs/`)
Follow the patterns outlined in the `docs/` folder when designing workflows that involve spawning independent agent worker nodes:
- **A2A Orchestration**: Use explicit protocol interfaces when communicating between isolated SI agents (using the project’s terminology). Ensure one agent serves as the coordinator while others act as execution workers.
- **Dispatching Parallel Agents**: Don't force one agent to do multiple isolated tasks sequentially. Spin up multiple isolated environments (or TMUX sessions) and invoke worker routines in parallel for faster results.
- **Subagent-Driven Development**: During complex execution tasks, break down the work into discrete chunks and farm it out to specialized subagents. You are the supervisor; they are the workers. Ensure they have clear constraints and output expected artifacts that you can subsequently review.

## Related skill

- `agent-workflows-subagent-driven-development` — the subagent-driven-development sub-skill, served as its own skill.
