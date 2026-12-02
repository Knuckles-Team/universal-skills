---
name: social-media-campaign
skill_type: workflow
description: >-
  Outline, draft, and edit sourced social post copy, render matching visual
  assets, and run a final readiness check. Use when a user has supplied a
  campaign objective, audience, and voice constraints and wants review-ready
  posts; this workflow never posts or schedules the campaign.
domain: social-workflows
license: MIT
requires: []
agent: content-orchestrator
team_config:
  name: social-media-campaign-team
  task_pattern: sourced social post copy and visual-asset drafting
  execution_mode: sequential
  specialist_ids:
    - content-outline-builder
    - content-draft-writer
    - copy-editor
    - canvas-design
    - publication-preflight
tags: [social, content, campaign, design]
concept: CONCEPT:SOCIAL-001
metadata:
  spec_digest: '4df7f4821695b666f0cdd0f6a252d8e33f46dd0aa5051094709a01d1fcf92133'
  version: '1.7.0'
  author: Knuckles-Team
---

# Social Media Campaign Workflow

Compose the named atomic skills without adding posting or scheduling logic
here.

## Inputs

Provide the campaign objective, audience, channel constraints, and voice guide.

## Steps

1. Build the outline by invoking `$content-outline-builder` with the campaign inputs. Verify that `approved_outline` is returned.
2. Draft posts by invoking `$content-draft-writer` with `approved_outline`. Verify that `post_drafts` has one draft per planned post.
3. Edit the copy by invoking `$copy-editor` with `post_drafts`. Verify that `edited_posts` is returned for every draft.
4. Render visuals by invoking `$canvas-design` with `edited_posts`. Verify that `campaign_visual_assets` lists one asset per post.
5. Run `$publication-preflight` on the posts and assets. Verify that `readiness_decision` is returned and that nothing was posted or scheduled.

### Step 0: content-outline-builder [skill: content-outline-builder]

Invoke `$content-outline-builder` with the workflow inputs.

Expected: `approved_outline`

### Step 1: content-draft-writer [skill: content-draft-writer] [depends_on: Step 0]

Invoke `$content-draft-writer` with the workflow inputs and
`approved_outline`.

Expected: `post_drafts`

### Step 2: copy-editor [skill: copy-editor] [depends_on: Step 1]

Invoke `$copy-editor` with `post_drafts` and the workflow inputs.

Expected: `edited_posts`

### Step 3: canvas-design [skill: canvas-design] [depends_on: Step 2]

Invoke `$canvas-design` with `edited_posts` to render matching
visual assets.

Expected: `campaign_visual_assets`

### Step 4: publication-preflight [skill: publication-preflight] [depends_on: Step 3]

Invoke `$publication-preflight` with `edited_posts`,
`campaign_visual_assets`, and the publication requirements.

Expected: `readiness_decision`

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `approved_outline` is rejected or empty | Objective or audience input is missing | Supply the campaign objective, audience and voice guide, and re-invoke `$content-outline-builder`. |
| `$canvas-design` yields no assets | `edited_posts` was empty or malformed | Re-invoke `$copy-editor` to regenerate `edited_posts`, and pass its output to `$canvas-design`. |
| `readiness_decision` is a fail | Posts or assets violate channel constraints | Read the failed checks in the decision, fix the named posts with `$copy-editor`, and re-run `$publication-preflight`. |

## Output

Return `edited_posts`, `campaign_visual_assets`, and `readiness_decision`. Do
not post or schedule the campaign.

## Execution

- **Run first:** Step 0 — `$content-outline-builder`.
- **After level 0:** Step 1 — `$content-draft-writer`.
- **After level 1:** Step 2 — `$copy-editor`.
- **After level 2:** Step 3 — `$canvas-design`.
- **After level 3:** Step 4 — `$publication-preflight`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Draft social post copy and render visual assets

## Steps

1. Initialize skill-graph-builder
   - Run: `skill-graph-builder.setup`
   - Verify: All inputs available
2. Execute skill-graph-builder
   - Run: `skill-graph-builder.execute`
   - Verify: Output produced
3. Verify skill-graph-builder results
   - Run: `skill-graph-builder.verify`
   - Verify: Success criteria met
4. Complete step 1 of skill-workflow-builder
   - Run: `mcp_tool`
   - Verify: Step 1 completes successfully
5. Complete step 2 of skill-workflow-builder
   - Run: `mcp_tool`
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
| Step 4 fails | The check did not hold: Step 1 completes successfully | - DAG has cycle: fix dependencies and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - DAG has cycle: fix dependencies and retry. |
<!-- spec:end -->
