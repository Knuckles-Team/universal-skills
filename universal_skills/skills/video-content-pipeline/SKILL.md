---
name: video-content-pipeline
skill_type: workflow
description: >-
  Outline and draft a video script, produce the edited video asset, and run a
  final readiness check. Use when a user has supplied a topic, audience, and
  voice constraints and wants a review-ready video; this workflow never
  publishes or uploads it.
domain: social-workflows
license: MIT
requires: []
agent: content-orchestrator
team_config:
  name: video-content-pipeline-team
  task_pattern: sourced video script drafting and asset production
  execution_mode: sequential
  specialist_ids:
    - content-outline-builder
    - content-draft-writer
    - creative-media
    - publication-preflight
tags: [social, content, video, editorial]
concept: CONCEPT:SOCIAL-001
metadata:
  spec_digest: '6f944be3f219f0566ec8be17e754bfeb49fef6e1743f42222c013e46035db1f6'
  version: '1.7.0'
  author: Knuckles-Team
---

# Video Content Pipeline Workflow

Compose the named atomic skills without adding publishing logic here.

## Inputs

Provide the topic, audience, length constraints, and voice guide.

## Steps

1. Build the outline by invoking `$content-outline-builder`. Verify that `approved_outline` is returned.
2. Write the script by invoking `$content-draft-writer` with `approved_outline`. Verify that `video_script` is returned.
3. Produce the video by invoking `$creative-media` with `video_script`. Verify that `video_asset` is a playable file.
4. Run `$publication-preflight` on the asset. Verify that `readiness_decision` is returned and nothing was uploaded.

### Step 0: content-outline-builder [skill: content-outline-builder]

Invoke `$content-outline-builder` with the workflow inputs.

Expected: `approved_outline`

### Step 1: content-draft-writer [skill: content-draft-writer] [depends_on: Step 0]

Invoke `$content-draft-writer` with the workflow inputs and
`approved_outline` to draft the video script.

Expected: `video_script`

### Step 2: creative-media [skill: creative-media] [depends_on: Step 1]

Invoke `$creative-media` with `video_script` to produce the edited
video asset.

Expected: `video_asset`

### Step 3: publication-preflight [skill: publication-preflight] [depends_on: Step 2]

Invoke `$publication-preflight` with `video_asset` and the
publication requirements.

Expected: `readiness_decision`

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `video_script` is too long | Length constraint not passed | Re-invoke `$content-draft-writer` with the length limit stated. |
| `video_asset` fails to render | Unsupported media or missing codec | Check the tool error, adjust the script media, and re-invoke `$creative-media`. |
| Preflight fails | Asset violates publication requirements | Fix the cited issues in the script or asset and re-run `$publication-preflight`. |

## Output

Return `video_asset` and `readiness_decision`. Do not publish or upload it.

## Execution

- **Run first:** Step 0 — `$content-outline-builder`.
- **After level 0:** Step 1 — `$content-draft-writer`.
- **After level 1:** Step 2 — `$creative-media`.
- **After level 2:** Step 3 — `$publication-preflight`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Draft video script and produce edited video asset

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
