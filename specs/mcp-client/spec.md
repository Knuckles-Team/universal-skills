# US-MCP-CLIENT — Universal MCP client for connecting to any MCP server

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `AGENT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/mcp-client/`
Part: skills.library — Skill library
Depends-on: mcp_client.py script, MCP servers (stdio/HTTP transport).
Code: `tests/test_mcp_client.py`

## User Scanners & Testing

### User Story 1 - Connect to any MCP server with configurable options (Priority: P1)

An agent needs to connect to any MCP server directly from a skill: list available tools, call tools, configure transport (stdio/HTTP), set timeouts, and separate informative logs from machine-readable results.

**Acceptance Scanners**.

1. **Given** an MCP server to connect to, **When** the agent loads mcp-client, ** Then** it connects via mcp_client.py (supports --command, --args, --env, --timeout, --debug, --quiet), separates informative logs (stderr) from machine-readable results (stdout), and supports stdio and HTTP transports.

## Edge Cases

- Server connection fails: check transport config and retry.
- Tool call fails: retry with different arguments.
- Timeout exceeded: increase --timeout and retry.

## Requirements

- **FR-001**: The workflow supports configurable timeouts, debug, and quiet modes. Rows: `US-MCP-CLIENT-R001`, `US-MCP-CLIENT-R001.1` to `.4`.
- **FR-002**: The workflow separates logs (stderr) from results (stdout). Rows: `US-MCP-CLIENT-R002`.
- **FR-003**: The workflow supports stdio and HTTP transports. Rows: `US-MCP-CLIENT-R003`.

## Success Criteria

- **SC-001**: The workflow connects, lists tools, and calls tools. Rows: `US-MCP-CLIENT-R001.1` through `.4`.
- **SC-002**: Logs are separated from results. Rows: `US-MCP-CLIENT-R002`.

## Assumptions

- mcp_client.py script is available.
- The target MCP server is reachable.

## Why a new spec

No spec owns the mcp-client skill that provides universal MCP client connectivity.

## Scope and interfaces

In scope: the mcp-client skill and its configurable connection options.

Out of scope: the individual MCP servers, the transport protocols, and the tool calls.
