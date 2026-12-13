---
name: social-media-influencer
description: >-
  Prepares a live stream broadcast title, updates style details, announces the live stream, and engages the audience using owncast-agent tools.
metadata:
  version: '1.9.0'
  spec_digest: '962e9be825f3b81df5e48240042f16ef2ffdf98ffa14e4068a5330a5bf9241f9'
  version: '1.9.0'
  skill_type: workflow
  domain: social-workflows
  agent: content_strategist
  team_config:
    name: content_creation_team
    task_pattern: content creation and social media management
    execution_mode: sequential
    specialist_ids:
      - content-creator
      - media-processor
    tool_assignments:
      content-creator: [graph_query, document_tools]
      media-processor: [graph_analyze]
  tags: ['social', 'streaming', 'broadcast', 'owncast-agent']
  concept: CONCEPT:SOCIAL-001
---

# Social Media Influencer Workflow

**CONCEPT:SOCIAL-001**

Prepares a live stream broadcast title, updates style details, announces the live stream, and engages the audience using owncast-agent tools.

<!-- spec:begin -->
## Goal

Prepares a live stream broadcast title, updates style details, announces the live stream, and engages the audience using owncast-agent tools.

## Steps

1. Update the broadcast title, welcome message and style with `owncast_objects` and `owncast_internal`.
   - Run: `owncast_objects`
   - Verify: `stream_status` returns the new title.
2. Announce the stream and post a welcome chat message with `owncast_external` and `owncast_chat`.
   - Run: `owncast_external`
   - Verify: `system_chat_post` is returned.
3. Persist results with `graph_write` as typed nodes and edges.
   - Run: `graph_write`
   - Verify: A `graph_query` lookup of the new nodes returns the persisted records.

## Outputs

- A `graph_query` lookup of the new nodes returns the persisted records.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `stream_status` returns the new title | Check the Owncast URL with `curl -sI <owncast-url>` and fix the configured host before re-running. |
| Step 2 fails | The check did not hold: `system_chat_post` is returned | Enable chat in the Owncast admin and call `owncast_chat` again. |
| Step 3 fails | The check did not hold: A `graph_query` lookup of the new nodes returns the persisted records | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 0: Social Media Influencer
**Agent**: `content-creator`
**Tools**: `graph_query, document_tools`

Update the live stream broadcast title, welcome message text, and style customization details using the owncast_objects and owncast_internal tools.
Expected: `stream_status, metadata`

### Step 1: Owncast Agent
**Agent**: `media-processor`
**Tools**: `graph_analyze`

Announce stream live status to connected social networks. Trigger an initial welcome notification message in the live stream chat using owncast_external and owncast_chat tools.
Expected: `system_chat_post, notification`

### Step 2: KG Persistence [depends_on: owncast-agent]
**Agent**: `media-processor`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Owncast calls return 401 | Admin credentials are missing or wrong | Set the Owncast admin password or token in the agent environment and repeat the `owncast_internal` call. |
| Title does not update | Stream server is unreachable | Check the Owncast URL with `curl -sI <owncast-url>` and fix the configured host before re-running. |
| Chat post is missing | Chat is disabled in Owncast | Enable chat in the Owncast admin and call `owncast_chat` again. |

## Output
- Social Media Influencer results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — Social Media Influencer; Step 1 — Owncast Agent
- **After level 0:** Step 2 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
