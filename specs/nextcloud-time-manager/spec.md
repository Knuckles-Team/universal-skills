# US-NEXTCLOUD-TIME-MANAGER — Retrieve and synchronize Nextcloud calendar and tasks

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/nextcloud-time-manager/`
Part: skills.library — Skill library
Depends-on: intake-agent, processor-agent, validator-agent (specialist agents with tools).
Code: `tests/test_nextcloud_time_manager.py`

## User Scenarios & Testing

### User Story 1 - Connect to Nextcloud, retrieve schedule, apply changes, persist (Priority: P1)

An operations coordinator needs to connect to Nextcloud using nextcloud-agent, retrieve latest calendar events and task files, interact with the user to discover scheduling modifications, and apply updates/adds/removes to synchronize their personal schedule.

**Acceptance Scenarios**.

1. **Given** a Nextcloud account, **When** the coordinator loads nextcloud-time-manager, **Then** it retrieves calendars and tasks (nextcloud_calendar list_calendars/list_calendar_events, nextcloud_files list_files, returns calendars/events/tasks), summarizes the schedule to the user and asks for changes (user_schedule_instructions records user confirmation), applies changes (nextcloud_calendar create_calendar_event, nextcloud_files write tools, re-listing shows changes), and persists with graph_write (graph_query returns new nodes).

## Edge Cases

- Nextcloud connection fails: retry with different endpoint.
- Calendar event creation fails: check event parameters and retry.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes four steps across three specialist agents. Rows: `US-NEXTCLOUD-TIME-MANAGER-R001`, `US-NEXTCLOUD-TIME-MANAGER-R001.1` to `.4`.
- **FR-002**: The workflow enforces user confirmation before changes. Rows: `US-NEXTCLOUD-TIME-MANAGER-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-NEXTCLOUD-TIME-MANAGER-R003`.

## Success Criteria

- **SC-001**: The workflow retrieves, summarizes, applies, and persists. Rows: `US-NEXTCLOUD-TIME-MANAGER-R001.1` through `.4`.
- **SC-002**: User confirms all changes before application. Rows: `US-NEXTCLOUD-TIME-MANAGER-R002`.

## Assumptions

- The operations-coordinator agent is available.
- nextcloud-agent (nextcloud_calendar, nextcloud_files) is accessible.

## Why a new spec

No spec owns the nextcloud-time-manager workflow that synchronizes Nextcloud calendar and tasks.

## Scope and interfaces

In scope: the nextcloud-time-manager workflow skill and its four steps across three specialist agents.

Out of scope: the individual Nextcloud calendars, tasks, the nextcloud-agent, and the graph database.
