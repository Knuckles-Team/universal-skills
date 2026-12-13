---
name: servicenow-change-tracker
description: >-
  Fetch active ServiceNow Change Requests sorted chronologically
metadata:
  version: '1.9.0'
  spec_digest: 'ee3d5ef5ee8eb2da85b483d990ca64fe92a6db4f463e48234e009cd89e8002de'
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
  tags: [ops, servicenow-change-tracker]
  concept: CONCEPT:KG-2.12
---

# Servicenow Change Tracker Workflow

**CONCEPT:KG-2.12**

Fetch active ServiceNow Change Requests sorted chronologically

<!-- spec:begin -->
## Goal

Fetch active ServiceNow Change Requests sorted chronologically

## Steps

1. Fetch active change requests with `servicenow_get_change_requests` using `sysparm_query="active=true^ORDERBYdescsys_created_on"`.
   - Run: `servicenow_get_change_requests`
   - Verify: The returned list is ordered newest first.
2. Show the change log and maintenance windows from `servicenow_get_change_requests` and ask which change to inspect.
   - Run: `servicenow_get_change_requests`
   - Verify: The user named a specific change ticket or declined to inspect.
3. Retrieve details with `servicenow_get_change_request` and `servicenow_check_change_request_conflict` using `change_request_sys_id="<sys_id>"`.
   - Run: `servicenow_get_change_request`
   - Verify: Both calls succeeded and the conflict report is present.
4. Present the `servicenow_get_change_request` payload, risk factors, conflict scan and approval paths to the user.
   - Run: `servicenow_get_change_request`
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
| Step 1 fails | The check did not hold: The returned list is ordered newest first | Call again passing `change_request_sys_id="<sys_id>"`. |
| Step 2 fails | The check did not hold: The user named a specific change ticket or declined to inspect | Stop, read the output of `servicenow_get_change_requests`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: Both calls succeeded and the conflict report is present | Call again passing `change_request_sys_id="<sys_id>"`. |
| Step 4 fails | The check did not hold: The user confirmed the summary before any follow-up action | Call again passing `change_request_sys_id="<sys_id>"`. |
| Step 5 fails | The check did not hold: A follow-up `graph_query` returns the new nodes linked to existing domain entities | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |
<!-- spec:end -->

### Step 0: ServiceNow Change-Request Query [skill: servicenow-api]
**Agent**: `intake-agent`
**Tools**: `graph_query, nc_files`

Retrieve a list of active change requests using `servicenow_get_change_requests`. Specify a chronological descending query with `sysparm_query=\"active=true^ORDERBYdescsys_created_on\"`.

### Step 1: Change-Selection Interaction [skill: user-interaction]
**Agent**: `processor-agent`
**Tools**: `graph_analyze, document_tools`

Display the chronological change log and scheduled maintenance windows to the user. Ask if they wish to inspect a specific change ticket or analyze scheduling conflicts.

### Step 2: ServiceNow Change-Request Inspection [skill: servicenow-api]
**Agent**: `validator-agent`
**Tools**: `graph_query`

Retrieve comprehensive details for the selected change request ID using `servicenow_get_change_request` and `servicenow_check_change_request_conflict` to detect environmental schedule clashes. Both take `change_request_sys_id="<sys_id>"` — the underlying `ChangeManagementModel` field is `change_request_sys_id`, not `sys_id`; passing `sys_id` is silently dropped and the call fails with `MissingParameterError`.

### Step 3: Change-Detail Presentation [skill: user-interaction]
**Agent**: `report-agent`
**Tools**: `graph_write, document_tools`

Present the detailed change payload, risk factors, conflict scan report, and approval paths to the user.

### Step 4: KG Persistence [depends_on: Step 3]
**Agent**: `report-agent`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Call fails with `MissingParameterError` | `sys_id` was passed instead of `change_request_sys_id` | Call again passing `change_request_sys_id="<sys_id>"`. |
| List is empty | The query filter excludes all records | Loosen `sysparm_query` and check access rights of the ServiceNow account. |
| `graph_write` persistence is rejected | A node has no type or no link target | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |

## Output
- Servicenow Change Tracker results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Human Oversight Required
✅ Critical decisions require human review and approval.

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — ServiceNow Change-Request Query; Step 1 — Change-Selection Interaction; Step 2 — ServiceNow Change-Request Inspection; Step 3 — Change-Detail Presentation
- **After level 0:** Step 4 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
