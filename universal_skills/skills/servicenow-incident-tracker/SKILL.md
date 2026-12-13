---
name: servicenow-incident-tracker
description: >-
  Fetch active ServiceNow incidents ordered with higher priority showing first
metadata:
  version: '1.9.0'
  spec_digest: 'eec07deea121b1773590f3283176fe76c6646c106048360ec075ce42cb53ca78'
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
  tags: [ops, servicenow-incident-tracker]
  concept: CONCEPT:KG-2.12
---

# Servicenow Incident Tracker Workflow

**CONCEPT:KG-2.12**

Fetch active ServiceNow incidents ordered with higher priority showing first

<!-- spec:begin -->
## Goal

Fetch active ServiceNow incidents ordered with higher priority showing first

## Steps

1. Fetch active incidents with `servicenow_get_incidents` using `sysparm_query="active=true^ORDERBYpriority"`.
   - Run: `servicenow_get_incidents`
   - Verify: Critical priority incidents appear first.
2. Present the prioritized incidents from `servicenow_get_incidents` and ask which to inspect.
   - Run: `servicenow_get_incidents`
   - Verify: The user selected an incident or declined to inspect.
3. Fetch full details with `servicenow_get_incident` using `incident_id="<sys_id>"`.
   - Run: `servicenow_get_incident`
   - Verify: The response contains history, comments and SLA fields.
4. Display the `servicenow_get_incident` history, comments, SLA status and remediation plan to the user.
   - Run: `servicenow_get_incident`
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
| Step 1 fails | The check did not hold: Critical priority incidents appear first | Stop, read the output of `servicenow_get_incidents`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: The user selected an incident or declined to inspect | Stop, read the output of `servicenow_get_incidents`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: The response contains history, comments and SLA fields | Call again passing `incident_id="<sys_id>"`. |
| Step 4 fails | The check did not hold: The user confirmed the summary before any follow-up action | Stop, read the output of `servicenow_get_incident`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: A follow-up `graph_query` returns the new nodes linked to existing domain entities | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |
<!-- spec:end -->

### Step 0: ServiceNow Incident Query [skill: servicenow-api]
**Agent**: `intake-agent`
**Tools**: `graph_query, nc_files`

Retrieve the list of active incidents using `servicenow_get_incidents`. Pass `sysparm_query=\"active=true^ORDERBYpriority\"` to ensure critical priority incidents appear first.

### Step 1: Incident-Selection Interaction [skill: user-interaction]
**Agent**: `processor-agent`
**Tools**: `graph_analyze, document_tools`

Present the list of prioritized incidents to the user. Request selection of a specific incident for deeper inspection or action.

### Step 2: ServiceNow Incident Inspection [skill: servicenow-api]
**Agent**: `validator-agent`
**Tools**: `graph_query`

Fetch full details for the selected incident ID using `servicenow_get_incident` with `incident_id="<sys_id>"` — the underlying `IncidentModel` field is `incident_id`, not `sys_id`; passing `sys_id` is silently dropped and the call fails with `MissingParameterError`.

### Step 3: Incident-Detail Presentation [skill: user-interaction]
**Agent**: `report-agent`
**Tools**: `graph_write, document_tools`

Display the comprehensive incident history, comments, SLA status, and proposed remediation plan to the user.

### Step 4: KG Persistence [depends_on: Step 3]
**Agent**: `report-agent`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Call fails with `MissingParameterError` | `sys_id` was passed instead of `incident_id` | Call again passing `incident_id="<sys_id>"`. |
| List is empty | The query filter excludes all records | Loosen `sysparm_query` and check access rights of the ServiceNow account. |
| `graph_write` persistence is rejected | A node has no type or no link target | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |

## Output
- Servicenow Incident Tracker results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Human Oversight Required
✅ Critical decisions require human review and approval.

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — ServiceNow Incident Query; Step 1 — Incident-Selection Interaction; Step 2 — ServiceNow Incident Inspection; Step 3 — Incident-Detail Presentation
- **After level 0:** Step 4 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
