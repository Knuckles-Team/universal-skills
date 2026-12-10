# US-SERVICENOW-TRM-TRACKER — Fetch and inspect active ServiceNow TRM Requests

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/servicenow-trm-tracker/`
Part: skills.library — Skill library
Depends-on: intake-agent, processor-agent, validator-agent, report-agent (specialist agents with tools).
Code: `tests/test_servicenow_trm_tracker.py`

## User Scenarios & Testing

### User Story 1 - Query TRM requests and inspect compliance (Priority: P1)

An operations coordinator needs to fetch active ServiceNow TRM (Technology Reference Model) Requests, inspect specific requests, and persist results.

**Acceptance Scenarios**.

1. **Given** a ServiceNow account, **When** the coordinator loads servicenow-trm-tracker, **Then** it queries the TRM requests table (servicenow_get_table, sysparm_query="active=true^ORDERBYdescsys_created_on", sysparm_limit=20, newest first, at most 20), presents the TRM compliance queue and asks which to analyze (user selected a request or declined), fetches full fields (servicenow_get_table_record, includes developer requirements fields), displays evaluation logs/software category status/next assessment steps to user (user confirmed summary before any follow-up), and persists with graph_write (graph_query returns new nodes).

## Edge Cases

- No active TRM requests: report and exit.
- Record fetch fails: retry with different params.
- Compliance check fails: note and continue.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-SERVICENOW-TRM-TRACKER-R001`, `US-SERVICENOW-TRM-TRACKER-R001.1` to `.5`.
- **FR-002**: The workflow enforces user confirmation before follow-up actions. Rows: `US-SERVICENOW-TRM-TRACKER-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-SERVICENOW-TRM-TRACKER-R003`.

## Success Criteria

- **SC-001**: The workflow queries, presents, fetches, displays, and persists. Rows: `US-SERVICENOW-TRM-TRACKER-R001.1` through `.5`.
- **SC-002**: User confirms before any follow-up. Rows: `US-SERVICENOW-TRM-TRACKER-R002`.

## Assumptions

- The operations-coordinator agent is available.
- servicenow-agent is accessible.

## Why a new spec

No spec owns the servicenow-trm-tracker workflow that fetches and inspects active ServiceNow TRM Requests.

## Scope and interfaces

In scope: the servicenow-trm-tracker workflow skill and its five steps across four specialist agents.

Out of scope: the individual ServiceNow TRM requests, the servicenow-agent, and the graph database.
