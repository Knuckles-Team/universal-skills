---
name: meme-factory-pipeline
skill_type: workflow
description: >-
  Draft caption copy and render it composed onto a visual asset, then run a final
  readiness check. Use when a user has supplied a topic/reference and voice
  constraints and wants a review-ready meme image; this workflow never posts or
  schedules it.
domain: social-workflows
license: MIT
requires: []
agent: content-orchestrator
team_config:
  name: meme-factory-pipeline-team
  task_pattern: meme caption drafting and visual composition
  execution_mode: sequential
  specialist_ids:
    - content-draft-writer
    - canvas-design
    - publication-preflight
tags: [social, content, meme, design]
concept: CONCEPT:SOCIAL-001
metadata:
  spec_digest: '04fc9a64f716471a6903ca465d4bdb8b49e66fc8c5bd9052a08c0e7c25f819fe'
  version: '1.7.0'
  author: Knuckles-Team
---

# Meme Factory Pipeline Workflow

Compose the named atomic skills without adding posting or scheduling logic
here.

## Inputs

Provide the topic/reference, voice guide, and publication requirements.

## Steps

1. Invoke `$content-draft-writer` with the topic, reference and voice guide. Verify that the result contains a non-empty `caption_draft`.
2. Invoke `$canvas-design` with `caption_draft`. Verify that the result contains a non-empty `meme_image`.
3. Invoke `$publication-preflight` with `meme_image` and the publication requirements. Verify that the result contains a non-empty `readiness_decision`.

### Step 0: content-draft-writer [skill: content-draft-writer]

Invoke `$content-draft-writer` with the workflow inputs to draft the
caption copy.

Expected: `caption_draft`

### Step 1: canvas-design [skill: canvas-design] [depends_on: Step 0]

Invoke `$canvas-design` with `caption_draft` to render the composed
meme image.

Expected: `meme_image`

### Step 2: publication-preflight [skill: publication-preflight] [depends_on: Step 1]

Invoke `$publication-preflight` with `meme_image` and the publication
requirements.

Expected: `readiness_decision`

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Caption off-voice | Voice guide was not supplied | Provide the voice guide and re-invoke `$content-draft-writer` |
| Image text overflows | Caption too long for the canvas | Shorten `caption_draft` and re-invoke `$canvas-design` |
| Preflight rejects the image | Publication requirements not met | Read the objections in `readiness_decision`, fix the named items, and re-run `$publication-preflight` |

## Output

Return `meme_image` and `readiness_decision`. Do not post or schedule it.

## Execution

- **Run first:** Step 0 — `$content-draft-writer`.
- **After level 0:** Step 1 — `$canvas-design`.
- **After level 1:** Step 2 — `$publication-preflight`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Draft meme caption and render visual composition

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
