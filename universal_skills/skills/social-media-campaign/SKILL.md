---
name: social-media-campaign
description: >-
  Outline, draft, and edit sourced social post copy, render matching visual
  assets, and run a final readiness check. Use when a user has supplied a
  campaign objective, audience, and voice constraints and wants review-ready
  posts; this workflow never posts or schedules the campaign.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '24cfa597a5cd2bfc28c079fc7495a8922395a3805ea322020d4c074a2e838982'
  version: '1.9.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: social-workflows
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
---

# Social Media Campaign Workflow

Compose the named atomic skills without adding posting or scheduling logic
here.

## Inputs

Provide the campaign objective, audience, channel constraints, and voice guide.

<!-- spec:begin -->
## Goal

Outline, draft, and edit sourced social post copy, render matching visual assets, and run a final readiness check.

## Steps

1. Build the outline by invoking `$content-outline-builder` with the campaign inputs.
   - Run: `$content-outline-builder`
   - Verify: `approved_outline` is returned.
2. Draft posts by invoking `$content-draft-writer` with `approved_outline`.
   - Run: `$content-draft-writer`
   - Verify: `post_drafts` has one draft per planned post.
3. Edit the copy by invoking `$copy-editor` with `post_drafts`.
   - Run: `$copy-editor`
   - Verify: `edited_posts` is returned for every draft.
4. Render visuals by invoking `$canvas-design` with `edited_posts`.
   - Run: `$canvas-design`
   - Verify: `campaign_visual_assets` lists one asset per post.
5. Run `$publication-preflight` on the posts and assets.
   - Run: `$publication-preflight`
   - Verify: `readiness_decision` is returned and that nothing was posted or scheduled.

## Outputs

- `readiness_decision` is returned and that nothing was posted or scheduled.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `approved_outline` is returned | Supply the campaign objective, audience and voice guide, and re-invoke `$content-outline-builder`. |
| Step 2 fails | The check did not hold: `post_drafts` has one draft per planned post | Supply the campaign objective, audience and voice guide, and re-invoke `$content-outline-builder`. |
| Step 3 fails | The check did not hold: `edited_posts` is returned for every draft | Re-invoke `$copy-editor` to regenerate `edited_posts`, and pass its output to `$canvas-design`. |
| Step 4 fails | The check did not hold: `campaign_visual_assets` lists one asset per post | Re-invoke `$copy-editor` to regenerate `edited_posts`, and pass its output to `$canvas-design`. |
| Step 5 fails | The check did not hold: `readiness_decision` is returned and that nothing was posted or scheduled | Read the failed checks in the decision, fix the named posts with `$copy-editor`, and re-run `$publication-preflight`. |
<!-- spec:end -->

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
