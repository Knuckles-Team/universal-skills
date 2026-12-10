# US-SERVICENOW-INCIDENT-TRACKER — Fetch and inspect active ServiceNow incidents

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/servicenow-incident-tracker/`
Part: skills.library — Skill library
Depends-on: intake-agent, processor-agent, validator-agent, report-agent (specialist agents with tools).
Code: `tests/test_servicenow_incident_tracker.py`

## User Scenarios & Testing

### User Story 1 - Fetch active incidents prioritized by severity (Priority: P1)

An operations coordinator needs to fetch active ServiceNow incidents ordered with higher priority showing first, inspect specific incidents, and persist results.

**Acceptance Scenarios**.

1. **Given** a ServiceNow account, **When** the coordinator loads servicenow-incident-tracker, **Then** it fetches active incidents (servicenow_get_incidents, sysparm_query="active=true^ORDERBYpriority", critical priority incidents appear first), presents the prioritized incidents and asks which to inspect (user selected an incident or declined), fetches full details (servicenow_get_incident, incident_id, response contains history/comments/SLA fields), displays history/comments/SLA status/remediation plan to user (user confirmed summary before any follow-up), and persists with graph_write (graph_query returns new nodes).

## Edge Cases

- No active incidents: report and exit.
- Incident details fetch fails: retry with different params.
- SLA check fails: note and continue.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-SERVICENOW-INCIDENT-TRACKER-R001`, `US-SERVICENOW-INCIDENT-TRACKER-R001.1` to `.5`.
- **FR-002**: The workflow enforces user confirmation before follow-up actions. Rows: `US-SERVICENOW-INCIDENT-TRACKER-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-SERVICENOW-INCIDENT-TRACKER-R003`.

## Success Criteria

- **SC-001**: The workflow fetches, presents, fetches details, displays, and persists. Rows: `US-SERVICENOW-INCIDENT-TRACKER-R001.1` through `.5`.
- **SC-002**: Critical priority incidents appear first. Rows: `US-SERVICENOW-INCIDENT-TRACKER-R002`.

## Assumptions

- The operations-coordinator agent is available.
- servicenow-agent is accessible.

## Why a new spec

No spec owns the servicenow-incident-tracker workflow that fetches and inspects active ServiceNow incidents.

## Scope and interfaces

In scope: the servicenow-incident-tracker workflow skill and its five steps across four specialist agents.

Out of scope: the individual ServiceNow incidents, the servicenow-agent, and the graph database.
