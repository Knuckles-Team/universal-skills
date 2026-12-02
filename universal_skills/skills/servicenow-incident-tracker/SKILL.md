---
name: servicenow-incident-tracker
skill_type: workflow
description: >-
  Fetch active ServiceNow incidents ordered with higher priority showing first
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
metadata:
  spec_digest: 'b1666cef4e9dc73653a7892a0039b2080d098945b4bf1c23702260690f4457c7'
  version: '1.7.0'
---

# Servicenow Incident Tracker Workflow

**CONCEPT:KG-2.12**

Fetch active ServiceNow incidents ordered with higher priority showing first

## Steps

1. Fetch active incidents with `servicenow_get_incidents` using `sysparm_query="active=true^ORDERBYpriority"`. Verify that critical priority incidents appear first.
2. Present the prioritized incidents from `servicenow_get_incidents` and ask which to inspect. Verify that the user selected an incident or declined to inspect.
3. Fetch full details with `servicenow_get_incident` using `incident_id="<sys_id>"`. Verify that the response contains history, comments and SLA fields.
4. Display the `servicenow_get_incident` history, comments, SLA status and remediation plan to the user. Verify that the user confirmed the summary before any follow-up action.
5. Persist the results as typed nodes and edges with `graph_write`. Verify that a follow-up `graph_query` returns the new nodes linked to existing domain entities.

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

<!-- spec:begin -->
## Goal

Fetch and inspect active ServiceNow incidents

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
