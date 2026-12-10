# US-SERVICENOW-CHANGE-TRACKER — Fetch and inspect active ServiceNow Change Requests

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/servicenow-change-tracker/`
Part: skills.library — Skill library
Depends-on: intake-agent, processor-agent, validator-agent, report-agent (specialist agents with tools).
Code: `tests/test_servicenow_change_tracker.py`

## User Scenarios & Testing

### User Story 1 - Fetch active Change Requests, inspect, persist (Priority: P1)

An operations coordinator needs to fetch active ServiceNow Change Requests sorted chronologically, inspect specific changes, and persist results.

**Acceptance Scenarios**.

1. **Given** a ServiceNow account, **When** the coordinator loads servicenow-change-tracker, **Then** it fetches active change requests (servicenow_get_change_requests, sysparm_query="active=true^ORDERBYdescsys_created_on", ordered newest first), shows the change log and maintenance windows and asks which to inspect (user named a specific change ticket or declined), retrieves details (servicenow_get_change_request and servicenow_check_change_request_conflict, both succeeded and conflict report present), presents payload/risk factors/conflict scan/approval paths to user (user confirmed summary before any follow-up), and persists with graph_write (graph_query returns new nodes).

## Edge Cases

- No active changes: report and exit.
- Change details fetch fails: retry with different params.
- Conflict check fails: note and continue.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-SERVICENOW-CHANGE-TRACKER-R001`, `US-SERVICENOW-CHANGE-TRACKER-R001.1` to `.5`.
- **FR-002**: The workflow enforces user confirmation before follow-up actions. Rows: `US-SERVICENOW-CHANGE-TRACKER-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-SERVICENOW-CHANGE-TRACKER-R003`.

## Success Criteria

- **SC-001**: The workflow fetches, inspects, presents, and persists. Rows: `US-SERVICENOW-CHANGE-TRACKER-R001.1` through `.5`.
- **SC-002**: User confirms before any follow-up. Rows: `US-SERVICENOW-CHANGE-TRACKER-R002`.

## Assumptions

- The operations-coordinator agent is available.
- servicenow-agent is accessible.

## Why a new spec

No spec owns the servicenow-change-tracker workflow that fetches and inspects active ServiceNow Change Requests.

## Scope and interfaces

In scope: the servicenow-change-tracker workflow skill and its five steps across four specialist agents.

Out of scope: the individual ServiceNow Change Requests, the servicenow-agent, and the graph database.
