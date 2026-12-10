# US-SOCIAL-MEDIA-INFLUENCER — Manage live stream broadcast and audience engagement

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SOCIAL-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/social-media-influencer/`
Part: skills.library — Skill library
Depends-on: content-creator, media-processor (specialist agents with tools).
Code: `tests/test_social_media_influencer.py`

## User Scenarios & Testing

### User Story 1 - Update broadcast title, announce stream, and engage audience (Priority: P1)

A content strategist needs to prepare a live stream broadcast title, update style details, announce the live stream, and engage the audience using owncast-agent tools.

**Acceptance Scenarios**.

1. **Given** a live stream to manage, **When** the strategist loads social-media-influencer, ** Then** it updates the broadcast title, welcome message, and style with owncast_objects and owncast_internal (stream_status returns the new title), announces the stream and posts a welcome chat message with owncast_external and owncast_chat (system_chat_post is returned), and persists results with graph_write as typed nodes and edges (graph_query returns persisted records).

## Edge Cases

- Broadcast title update fails: retry with different title.
- Chat message fails: retry with different message format.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes three steps across two specialist agents. Rows: `US-SOCIAL-MEDIA-INFLUENCER-R001`, `US-SOCIAL-MEDIA-INFLUENCER-R001.1` to `.3`.
- **FR-002**: The workflow enforces broadcast title update verification. Rows: `US-SOCIAL-MEDIA-INFLUENCER-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-SOCIAL-MEDIA-INFLUENCER-R003`.

## Success Criteria

- **SC-001**: The workflow updates broadcast, announces, and persists. Rows: `US-SOCIAL-MEDIA-INFLUENCER-R001.1` through `.3`.
- **SC-002**: Broadcast title is confirmed before announcing. Rows: `US-SOCIAL-MEDIA-INFLUENCER-R002`.

## Assumptions

- The content-strategist agent is available.
- owncast-agent (owncast_objects, owncast_internal, owncast_external, owncast_chat) is accessible.

## Why a new spec

No spec owns the social-media-influencer skill that manages live stream broadcasts and audience engagement.

## Scope and interfaces

In scope: the social-media-influencer skill and its three steps across two specialist agents.

Out of scope: the individual live stream broadcasts, the owncast-agent, and the graph database.
