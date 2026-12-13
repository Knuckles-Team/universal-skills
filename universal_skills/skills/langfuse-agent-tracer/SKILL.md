---
name: langfuse-agent-tracer
description: >-
  Automatically queries Langfuse sessions and traces to isolate meristem execution runs and diagnose spawned agent orchestration errors or performance drops.
metadata:
  version: '1.9.0'
  spec_digest: 'a55731c8050cf5fb5841a6611af1db5d4aa3ebf1fa5344e6e4c41668904a675c'
  version: '1.9.0'
  skill_type: workflow
  domain: development-workflows
  agent: dev_ops_engineer
  team_config:
    name: development_operations_team
    task_pattern: development workflow automation
    execution_mode: parallel
    specialist_ids:
      - scanner-agent
      - builder-agent
      - validator-agent
    tool_assignments:
      scanner-agent: [rep_rm_workspace, rep_rm_git]
      builder-agent: [rep_rm_projects]
      validator-agent: [rep_rm_projects, gl_pipelines]
  tags: ['langfuse', 'telemetry', 'tracing', 'monitoring', 'debugging', 'langfuse-mcp']
  concept: CONCEPT:DEV-001
---

# Langfuse Agent Tracer Workflow

**CONCEPT:DEV-001**

Automatically queries Langfuse sessions and traces to isolate meristem execution runs and diagnose spawned agent orchestration errors or performance drops.

<!-- spec:begin -->
## Goal

Automatically queries Langfuse sessions and traces to isolate meristem execution runs and diagnose spawned agent orchestration errors or performance drops.

## Steps

1. List traces with `langfuse-mcp` using `trace_list` or `sessions_list` filtered by agent tags.
   - Run: `langfuse-mcp`
   - Verify: `trace_list_data` is non-empty.
2. Present the dashboard of executions highlighting warnings, high latencies and errors, and ask for a trace choice.
   - Run: `selected_trace_id`
   - Verify: `selected_trace_id` is recorded.
3. Fetch details with the `trace_get` action for `selected_trace_id`.
   - Run: `trace_get`
   - Verify: `trace_span_details` has the span tree with inputs and outputs.
4. Persist findings with `graph_write`.
   - Run: `graph_write`
   - Verify: `graph_query` returns the new nodes.

## Outputs

- `graph_query` returns the new nodes.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `trace_list_data` is non-empty | Stop, read the output of `langfuse-mcp`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: `selected_trace_id` is recorded | Extend the time window and list again. |
| Step 3 fails | The check did not hold: `trace_span_details` has the span tree with inputs and outputs | Stop, read the output of `trace_get`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `graph_query` returns the new nodes | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 0: list-agent-traces [skill: langfuse-mcp]
**Agent**: `scanner-agent`
**Tools**: `rep_rm_workspace, rep_rm_git`

Retrieve lists of traces or recent sessions filtered by tags representing spawned agents or the agent orchestrator using trace_list or sessions_list actions.
Expected: `trace_list_data, active_sessions`

### Step 1: User Interaction
**Agent**: `builder-agent`
**Tools**: `rep_rm_projects`

Present a structured dashboard of agent executions, highlighting traces with warning levels, high latencies, or error logs. Prompt the user to select an execution trace for deep analysis.
Expected: `selected_trace_id, diagnosis_notes`

### Step 2: fetch-trace-details [skill: langfuse-mcp]
**Agent**: `validator-agent`
**Tools**: `rep_rm_projects, gl_pipelines`

Retrieve complete telemetry span trees, inputs, outputs, and prompt details for the selected execution trace using the trace_get action.
Expected: `trace_span_details`

### Step 3: KG Persistence [depends_on: Step 0, Step 2]
**Agent**: `validator-agent`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| No traces returned | Tag filter too narrow or wrong project | Broaden the filter and check the Langfuse project connection, then re-run `trace_list`. |
| `trace_get` fails | Trace id invalid or purged | Pick another id from `trace_list_data`. |
| Dashboard has no errors | Window too short | Extend the time window and list again. |

## Output
- Langfuse Agent Tracer results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — list-agent-traces; Step 1 — User Interaction; Step 2 — fetch-trace-details
- **After level 0:** Step 3 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
