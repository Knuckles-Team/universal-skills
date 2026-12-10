# US-UNIFIED-TASK-TRACKER — Unified task dashboard across Jira and Plane

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/unified-task-tracker/`
Part: skills.library — Skill library
Depends-on: intake-agent, processor-agent, validator-agent, report-agent (specialist agents with tools).
Code: `tests/test_unified_task_tracker.py`

## User Scenarios & Testing

### User Story 1 - Query Jira and Plane, present unified dashboard, push updates (Priority: P1)

An operations coordinator needs to automatically discover and query configured trackers (Jira/atlassian-agent, Plane/plane-agent, or both) to retrieve assigned and stale issues, present a unified schedule dashboard, and push synced updates.

**Acceptance Scenarios**.

1. **Given** configured trackers, **When** the coordinator loads unified-task-tracker, **Then** it queries Jira (atlassian_jira_issue, assignee=currentUser(), active or stale, jira_issues returned), queries Plane (plane_list_work_items, plane_work_items returned), presents a combined dashboard and collects the user's updates (progress_updates recorded), pushes Jira changes (atlassian_jira_comment and atlassian_jira_issue, jira_update_results reports success), and pushes Plane changes (plane_create_work_item_comment, plane_update_results reports success).

## Edge Cases

- Jira query fails: retry with different params.
- Plane query fails: retry with different params.
- Update push fails: note and retry.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-UNIFIED-TASK-TRACKER-R001`, `US-UNIFIED-TASK-TRACKER-R001.1` to `.5`.
- **FR-002**: The workflow supports both Jira and Plane trackers. Rows: `US-UNIFIED-TASK-TRACKER-R002`.
- **FR-003**: The workflow pushes synced updates to both trackers. Rows: `US-UNIFIED-TASK-TRACKER-R003`.

## Success Criteria

- **SC-001**: The workflow queries both trackers, presents dashboard, and pushes updates. Rows: `US-UNIFIED-TASK-TRACKER-R001.1` through `.5`.
- **SC-002**: Both Jira and Plane are queried when configured. Rows: `US-UNIFIED-TASK-TRACKER-R002`.

## Assumptions

- The operations-coordinator agent is available.
- atlassian-agent (atlassian_jira_issue, atlassian_jira_comment) and plane-agent (plane_list_work_items, plane_create_work_item_comment) are accessible.

## Why a new spec

No spec owns the unified-task-tracker workflow that provides a unified task dashboard across Jira and Plane.

## Scope and interfaces

In scope: the unified-task-tracker workflow skill and its five steps across four specialist agents.

Out of scope: the individual Jira/Plane issues, the MCP servers, and the graph database.
