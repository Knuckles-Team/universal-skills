---
name: meme-factory-pipeline
description: >-
  Draft caption copy and render it composed onto a visual asset, then run a final
  readiness check. Use when a user has supplied a topic/reference and voice
  constraints and wants a review-ready meme image; this workflow never posts or
  schedules it.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'e0ec88ca1b40e8342cb72efb44ed7ddc4ad5b1710c07bbb46c89f1a3a72490ee'
  version: '1.9.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: social-workflows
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
---

# Meme Factory Pipeline Workflow

Compose the named atomic skills without adding posting or scheduling logic
here.

## Inputs

Provide the topic/reference, voice guide, and publication requirements.

<!-- spec:begin -->
## Goal

Draft caption copy and render it composed onto a visual asset, then run a final readiness check.

## Steps

1. Invoke `$content-draft-writer` with the topic, reference and voice guide.
   - Run: `$content-draft-writer`
   - Verify: The result contains a non-empty `caption_draft`.
2. Invoke `$canvas-design` with `caption_draft`.
   - Run: `$canvas-design`
   - Verify: The result contains a non-empty `meme_image`.
3. Invoke `$publication-preflight` with `meme_image` and the publication requirements.
   - Run: `$publication-preflight`
   - Verify: The result contains a non-empty `readiness_decision`.

## Outputs

- The result contains a non-empty `readiness_decision`.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The result contains a non-empty `caption_draft` | Provide the voice guide and re-invoke `$content-draft-writer` |
| Step 2 fails | The check did not hold: The result contains a non-empty `meme_image` | Shorten `caption_draft` and re-invoke `$canvas-design` |
| Step 3 fails | The check did not hold: The result contains a non-empty `readiness_decision` | Read the objections in `readiness_decision`, fix the named items, and re-run `$publication-preflight` |
<!-- spec:end -->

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
