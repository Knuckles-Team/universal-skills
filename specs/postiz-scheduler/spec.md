# US-POSTIZ-SCHEDULER — List social integrations, discover slots, schedule posts

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/postiz-scheduler/`
Part: skills.library — Skill library
Depends-on: intake-agent, processor-agent, validator-agent (specialist agents with tools).
Code: `tests/test_postiz_scheduler.py`

## User Scenarios & Testing

### User Story 1 - List integrations, discover slots, and schedule posts (Priority: P1)

An operations coordinator needs to automatically list active social integrations, discover slot availabilities, prompt the user for text/media content, and schedule posts via the Postiz MCP server.

**Acceptance Scanners**.

1. **Given** a Postiz account, **When** the coordinator loads postiz-scheduler, **Then** it lists active integrations and recommended slots (postiz_integrations list_integrations/check_connection, active_integrations non-empty), collects post body/media URLs/schedule from the user (post_content and release_time provided, user approved), creates and schedules the post (postiz_posts, postiz_uploads, post_creation_result contains post identifier and scheduled time), and persists with graph_write (graph_query returns new nodes).

## Edge Cases

- No active integrations: report and exit.
- Post creation fails: retry with different content.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes four steps across three specialist agents. Rows: `US-POSTIZ-SCHEDULER-R001`, `US-POSTIZ-SCHEDULER-R001.1` to `.4`.
- **FR-002**: The workflow enforces user approval before scheduling. Rows: `US-POSTIZ-SCHEDULER-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-POSTIZ-SCHEDULER-R003`.

## Success Criteria

- **SC-001**: The workflow lists integrations, collects content, schedules, and persists. Rows: `US-POSTIZ-SCHEDULER-R001.1` through `.4`.
- **SC-002**: User approves content before scheduling. Rows: `US-POSTIZ-SCHEDULER-R002`.

## Assumptions

- The operations-coordinator agent is available.
- postiz-agent (postiz_integrations, postiz_posts, postiz_uploads) is accessible.

## Why a new spec

No spec owns the postiz-scheduler workflow that lists social integrations and schedules posts.

## Scope and interfaces

In scope: the postiz-scheduler workflow skill and its four steps across three specialist agents.

Out of scope: the individual social integrations, the Postiz MCP server, and the graph database.
