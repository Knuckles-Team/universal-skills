---
name: multi-perspective-inquiry
description: >-
  On-demand multi-perspective (STORM) research inquiry — derive expert lenses, fan KG
  probes across their questions, map agreements/contradictions/blind-spots, and self-critique.
  Delegates to the native engine (research_artifact action=inquire) so the prompts never drift.
metadata:
  version: '1.9.0'
  spec_digest: '914a43f36b436c78ff58400f85ce6eaafe1ba29affa20210a64bf40d4ba0b982'
  version: '1.9.0'
  skill_type: workflow
  domain: research-workflows
  agent: research_coordinator
  team_config:
    name: perspectival_inquiry_team
    task_pattern: multi-perspective research inquiry and synthesis
    execution_mode: sequential
    specialist_ids:
      - inquiry-agent
    tool_assignments:
      inquiry-agent: [research_artifact, graph_query]
  tags: [research, storm, multi-perspective, contradiction-map]
---

# Multi-Perspective Inquiry Workflow (STORM, native)

Implements the native perspectival-inquiry engine (meristem concepts KG-2.127 /
KG-2.128 / KG-2.129).

Run Stanford's STORM method as a single delegated call to the native perspectival-inquiry
engine in `meristem` — distinct expert lenses ask different questions, the KG answers
each, and the result is a contradiction/agreement/blind-spot map plus a peer-review
self-critique whose frontier question is submitted as the next research loop.

This workflow is the **on-demand twin** of the loop's default behaviour: it does not
re-implement the STORM prompts, it calls `research_artifact action=inquire` (which the loop
also uses), so the two surfaces never drift.

<!-- spec:begin -->
## Goal

On-demand multi-perspective (STORM) research inquiry — derive expert lenses, fan KG probes across their questions, map agreements/contradictions/blind-spots, and self-critique.

## Steps

1. Call `research_artifact` with `action=inquire` and `topic=<topic>`.
   - Run: `research_artifact`
   - Verify: `inquiry_briefing` contains perspectives, agreements, divergences, `blind_spot` and `peer_review`.
2. Read back with `graph_query` over the `research_inquiry`, `perspective`, `agreement`, `contradiction`, `blind_spot` and `peer_review` nodes.
   - Run: `graph_query`
   - Verify: The frontier question appears as the queued next loop.

## Outputs

- The frontier question appears as the queued next loop.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `inquiry_briefing` contains perspectives, agreements, divergences, `blind_spot` and `peer_review` | Rephrase `topic` more specifically and call `research_artifact` again |
| Step 2 fails | The check did not hold: The frontier question appears as the queued next loop | Stop, read the output of `graph_query`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 1: Inquire
**Agent**: `inquiry-agent`
**Tools**: `research_artifact`

Call `research_artifact` with `action=inquire` and `topic=<the topic>`. The engine derives
the expert lenses, fans `acquire_for_topic` across each lens's questions, builds the
contradiction/agreement/blind-spot map, runs the peer-review, and (by default) materializes
the inquiry as typed KG nodes. Expected: `inquiry_briefing` — perspectives + agreements +
divergences + blind_spot + peer_review (dominant/missing lens, confidence, frontier question).

### Step 2: Read Back [depends_on: inquire]
**Agent**: `inquiry-agent`
**Tools**: `graph_query`

Query the materialized inquiry subgraph (`research_inquiry` / `perspective` / `agreement` /
`contradiction` / `blind_spot` / `peer_review` nodes) to present the briefing and surface
the frontier question that was queued as the next research loop. Expected:
`perspectival_briefing`.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Inquire returns no perspectives | Topic too vague | Rephrase `topic` more specifically and call `research_artifact` again |
| Readback finds no nodes | Materialization disabled | Re-run `inquire` with default materialization and query again |
| REST call refused | Auth missing | Use the MCP `research_artifact` call instead |

## Execution

This is a thin delegating workflow. Execute it via arbora rather than re-prompting:

- MCP: `research_artifact(action="inquire", topic="<topic>")`
- REST: `POST /api/research/inquire {"topic": "<topic>"}`
- Or run the whole workflow through `graph_orchestrate(action="execute_workflow",
  agent_name="multi-perspective-inquiry", task="<topic>")`.

The native engine is the single source of truth (`knowledge_graph/research/perspective.py`);
this skill only orchestrates the call and reads back the result.
