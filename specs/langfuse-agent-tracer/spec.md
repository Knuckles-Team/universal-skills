# US-AGENT-TRACE-QUERIES — Query agent-tracing sessions and traces for debugging

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/langfuse-agent-tracer/`
Depends-on: scanner-agent, builder-agent, validator-agent (specialist agents with tools).
Code: `tests/test_langfuse_agent_tracer.py`

## User Scanners & Testing

### User Story 1 - Isolate meristem execution runs and diagnose agent errors (Priority: P1)

A dev-ops engineer needs to automatically query the agent-tracing service's sessions and traces to isolate meristem execution runs and diagnose spawned agent orchestration errors or performance drops.

**Acceptance Scanners**.

1. **Given** a set of traces to debug, ** When** the engineer loads langfuse-agent-tracer, ** Then** it lists traces with langfuse-mcp (trace_list or sessions_list filtered by agent tags, trace_list_data is non-empty), presents a dashboard of executions highlighting warnings, high latencies, and errors (user selects a trace_id, selected_trace_id is recorded), fetches trace details (trace_get action, trace_span_details has span tree with inputs and outputs), and persists findings with graph_write (graph_query returns new nodes).

## Edge Cases

- No traces found: retry with different filter.
- Trace details fetch fails: retry with different trace ID.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes four steps across three specialist agents in parallel mode. Rows: `US-AGENT-TRACE-QUERIES-R001`, `US-AGENT-TRACE-QUERIES-R001.1` to `.4`.
- **FR-002**: The workflow presents a dashboard for user trace selection. Rows: `US-AGENT-TRACE-QUERIES-R002`.
- **FR-003**: The workflow persists findings to the KG. Rows: `US-AGENT-TRACE-QUERIES-R003`.

## Success Criteria

- **SC-001**: The workflow lists traces, presents dashboard, fetches details, and persists. Rows: `US-AGENT-TRACE-QUERIES-R001.1` through `.4`.
- **SC-002**: A user dashboard is presented for trace selection. Rows: `US-AGENT-TRACE-QUERIES-R002`.

## Assumptions

- The dev-ops-engineer agent is available.
- The agent-tracing MCP is accessible.

## Why a new spec

No spec owns the langfuse-agent-tracer skill that queries the agent-tracing service for debugging.

## Scope and interfaces

In scope: the langfuse-agent-tracer skill and its four steps across three specialist agents.

Out of scope: the individual traces, the agent-tracing MCP, and the Knowledge Graph.
