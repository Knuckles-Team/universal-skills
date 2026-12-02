---
name: multi-perspective-inquiry
skill_type: workflow
description: >-
  On-demand multi-perspective (STORM) research inquiry — derive expert lenses, fan KG
  probes across their questions, map agreements/contradictions/blind-spots, and self-critique.
  Delegates to the native engine (research_artifact action=inquire) so the prompts never drift.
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
metadata:
  spec_digest: '147d33de80ae9479cbaf497f5306b83e116f1242ab2280c3dc272b155a881066'
  version: '1.7.0'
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

## Steps

1. Call `research_artifact` with `action=inquire` and `topic=<topic>`. Verify that `inquiry_briefing` contains perspectives, agreements, divergences, `blind_spot` and `peer_review`.
2. Read back with `graph_query` over the `research_inquiry`, `perspective`, `agreement`, `contradiction`, `blind_spot` and `peer_review` nodes. Verify that the frontier question appears as the queued next loop.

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

<!-- spec:begin -->
## Goal

STORM multi-perspective research inquiry with contradiction mapping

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
