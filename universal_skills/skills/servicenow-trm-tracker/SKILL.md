---
name: servicenow-trm-tracker
skill_type: workflow
description: >-
  Fetch active ServiceNow TRM (Technology Reference Model) Requests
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
tags: [ops, servicenow-trm-tracker]
concept: CONCEPT:KG-2.12
metadata:
  spec_digest: 'fe02ede11aa1d0a2c033642b26752da11ad7c90e418fed1f78c987e3b8a9ec33'
  version: '1.7.0'
---

# Servicenow Trm Tracker Workflow

**CONCEPT:KG-2.12**

Fetch active ServiceNow TRM (Technology Reference Model) Requests

## Steps

1. Query the TRM requests table with `servicenow_get_table` using `sysparm_query="active=true^ORDERBYdescsys_created_on"` and `sysparm_limit=20`. Verify that the records are newest first and at most 20.
2. Present the TRM compliance queue from `servicenow_get_table` and ask which request to analyze. Verify that the user selected a request or declined.
3. Fetch full fields for the selected record with `servicenow_get_table_record`. Verify that the response includes the developer requirements fields.
4. Display the `servicenow_get_table_record` evaluation logs, software category status and next assessment steps to the user. Verify that the user confirmed the summary before any follow-up action.
5. Persist the results as typed nodes and edges with `graph_write`. Verify that a follow-up `graph_query` returns the new nodes linked to existing domain entities.

### Step 0: ServiceNow TRM-Queue Query [skill: servicenow-api]
**Agent**: `intake-agent`
**Tools**: `graph_query, nc_files`

Query the ServiceNow TRM requests table (typically `u_trm_request` or relevant `dmn_demand` table) using `servicenow_get_table`. Order by creation date descending with `sysparm_query="active=true^ORDERBYdescsys_created_on"` and `sysparm_limit=20`.

### Step 1: TRM-Selection Interaction [skill: user-interaction]
**Agent**: `processor-agent`
**Tools**: `graph_analyze, document_tools`

Present the latest TRM compliance evaluation queue to the user. Prompt them to select a request for deep tech stack compliance analysis.

### Step 2: ServiceNow TRM-Record Inspection [skill: servicenow-api]
**Agent**: `validator-agent`
**Tools**: `graph_query`

Fetch full fields and developer requirements for the selected TRM record using `servicenow_get_table_record`.

### Step 3: TRM-Assessment Presentation [skill: user-interaction]
**Agent**: `report-agent`
**Tools**: `graph_write, document_tools`

Display the architecture evaluation logs, software categories status, and next assessment workflow steps to the user.

### Step 4: KG Persistence [depends_on: Step 3]
**Agent**: `report-agent`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Table query returns nothing | The TRM table name differs from `u_trm_request` | Query the alternative `dmn_demand` table with `servicenow_get_table`. |
| Record fetch fails | The `sys_id` is wrong or inaccessible | Re-select the record from the queue and check access rights. |
| `graph_write` persistence is rejected | A node has no type or no link target | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |

## Output
- Servicenow Trm Tracker results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Human Oversight Required
✅ Critical decisions require human review and approval.

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — ServiceNow TRM-Queue Query; Step 1 — TRM-Selection Interaction; Step 2 — ServiceNow TRM-Record Inspection; Step 3 — TRM-Assessment Presentation
- **After level 0:** Step 4 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Fetch and inspect active ServiceNow TRM Requests

## Steps

1. Initialize mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.setup`
   - Verify: All inputs available
2. Execute mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.execute`
   - Verify: Output produced
3. Verify mcp-endpoint-oidc-tls-hardening results
   - Run: `mcp-endpoint-oidc-tls-hardening.verify`
   - Verify: Success criteria met
4. Complete step 1 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 1 completes successfully
5. Complete step 2 of mcp-installer
   - Run: `mcp_config`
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
| Step 4 fails | The check did not hold: Step 1 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
<!-- spec:end -->
