---
name: servicenow-trm-tracker
description: >-
  Fetch active ServiceNow TRM (Technology Reference Model) Requests
metadata:
  version: '1.9.0'
  spec_digest: '50ad40cd2e52888738bebe51a62ad2cfbb6a1d728b3e9b4147562c57ce22c73a'
  version: '1.9.0'
  skill_type: workflow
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
---

# Servicenow Trm Tracker Workflow

**CONCEPT:KG-2.12**

Fetch active ServiceNow TRM (Technology Reference Model) Requests

<!-- spec:begin -->
## Goal

Fetch active ServiceNow TRM (Technology Reference Model) Requests

## Steps

1. Query the TRM requests table with `servicenow_get_table` using `sysparm_query="active=true^ORDERBYdescsys_created_on"` and `sysparm_limit=20`.
   - Run: `servicenow_get_table`
   - Verify: The records are newest first and at most 20.
2. Present the TRM compliance queue from `servicenow_get_table` and ask which request to analyze.
   - Run: `servicenow_get_table`
   - Verify: The user selected a request or declined.
3. Fetch full fields for the selected record with `servicenow_get_table_record`.
   - Run: `servicenow_get_table_record`
   - Verify: The response includes the developer requirements fields.
4. Display the `servicenow_get_table_record` evaluation logs, software category status and next assessment steps to the user.
   - Run: `servicenow_get_table_record`
   - Verify: The user confirmed the summary before any follow-up action.
5. Persist the results as typed nodes and edges with `graph_write`.
   - Run: `graph_write`
   - Verify: A follow-up `graph_query` returns the new nodes linked to existing domain entities.

## Outputs

- A follow-up `graph_query` returns the new nodes linked to existing domain entities.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The records are newest first and at most 20 | Query the alternative `dmn_demand` table with `servicenow_get_table`. |
| Step 2 fails | The check did not hold: The user selected a request or declined | Query the alternative `dmn_demand` table with `servicenow_get_table`. |
| Step 3 fails | The check did not hold: The response includes the developer requirements fields | Re-select the record from the queue and check access rights. |
| Step 4 fails | The check did not hold: The user confirmed the summary before any follow-up action | Stop, read the output of `servicenow_get_table_record`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: A follow-up `graph_query` returns the new nodes linked to existing domain entities | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |
<!-- spec:end -->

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
