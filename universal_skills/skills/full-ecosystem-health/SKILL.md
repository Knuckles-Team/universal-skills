---
name: full-ecosystem-health
skill_type: workflow
description: >-
  End-to-end ecosystem health check across containers, system resources, workspace, and observability stack. This is the "canary" workflow that validates all infrastructure layers are operational.
domain: ops-workflows
agent: operations_coordinator
team_config:
  name: operations_team
  task_pattern: operational process coordination
  execution_mode: sequential
  specialist_ids:
    - intake-agent
    - processor-agent
    - validator-agent
    - report-agent
  tool_assignments:
    intake-agent: [graph_query, nc_files]
    processor-agent: [graph_analyze, document_tools]
    validator-agent: [graph_query]
    report-agent: [graph_write, document_tools]
tags: ['ecosystem', 'health', 'canary', 'full-stack']
concept: CONCEPT:KG-2.12
metadata:
  spec_digest: 'fb7f4d99f82bc930308bfcf26b7fb0fde8083eb5c964baf9f5cd7583fb1daabb'
  version: '1.7.0'
---

# Full Ecosystem Health Workflow

**CONCEPT:KG-2.12**

End-to-end ecosystem health check across containers, system resources, workspace, and observability stack. This is the "canary" workflow that validates all infrastructure layers are operational.

## Steps

1. Collect system stats with the `intake-agent` using `graph_query` and `nc_files`. Verify that `memory` and `cpu` values are returned.
2. List containers with the `processor-agent` using `graph_analyze`. Verify that each running container reports a health status.
3. Check Langfuse with the `validator-agent` using `graph_query`. Verify that a `health` value and recent traces are returned.
4. Review the workspace with the `report-agent` using `document_tools`. Verify that the workspace list and configuration are returned.
5. Persist results with `graph_write`. Verify that `graph_query` returns the new health nodes.

### Step 0: Systems Manager
**Agent**: `intake-agent`
**Tools**: `graph_query, nc_files`

Get system memory, CPU, and disk stats
Expected: `memory, cpu`

### Step 1: Container Manager Mcp
**Agent**: `processor-agent`
**Tools**: `graph_analyze, document_tools`

List all running Docker containers and their health status
Expected: `container, running`

### Step 2: Langfuse Mcp
**Agent**: `validator-agent`
**Tools**: `graph_query`

Check Langfuse health and list recent traces
Expected: `health`

### Step 3: Repository Manager Mcp
**Agent**: `report-agent`
**Tools**: `graph_write, document_tools`

List workspace actions and verify workspace configuration
Expected: `workspace, list`

### Step 4: KG Persistence [depends_on: repository-manager-mcp]
**Agent**: `report-agent`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Container list empty | `container-manager-mcp` unreachable | Check the connection and rerun the container step. |
| Langfuse health fails | Service down or credentials invalid | Inspect the Langfuse endpoint, restore it and rerun the check. |
| Results not persisted | `graph_write` error | Read the error, correct the node properties and rewrite. |

## Output
- Full Ecosystem Health results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Human Oversight Required
✅ Critical decisions require human review and approval.

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — Systems Manager; Step 1 — Container Manager Mcp; Step 2 — Langfuse Mcp; Step 3 — Repository Manager Mcp
- **After level 0:** Step 4 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

End-to-end ecosystem health check across all layers

## Steps

1. Initialize academic-alpha-scanner
   - Run: `academic-alpha-scanner.setup`
   - Verify: All inputs available
2. Execute academic-alpha-scanner
   - Run: `academic-alpha-scanner.execute`
   - Verify: Output produced
3. Verify academic-alpha-scanner results
   - Run: `academic-alpha-scanner.verify`
   - Verify: Success criteria met
4. Complete step 1 of agent-browser
   - Run: `agent-browser.step_1`
   - Verify: Step 1 completes successfully
5. Complete step 2 of agent-browser
   - Run: `agent-browser.step_2`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- `graph_query`
- `graph_orchestrate`
- `graph_analyze`
- `graph_write`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
<!-- spec:end -->
