---
name: video-content-pipeline
description: >-
  Outline and draft a video script, produce the edited video asset, and run a
  final readiness check. Use when a user has supplied a topic, audience, and
  voice constraints and wants a review-ready video; this workflow never
  publishes or uploads it.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '7763d408a5bae63a98f7887d13bd6dc8c63f38cce5eb18a32e13592015a119cf'
  version: '1.9.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: social-workflows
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
---

# Video Content Pipeline Workflow

Compose the named atomic skills without adding publishing logic here.

## Inputs

Provide the topic, audience, length constraints, and voice guide.

<!-- spec:begin -->
## Goal

Outline and draft a video script, produce the edited video asset, and run a final readiness check.

## Steps

1. Build the outline by invoking `$content-outline-builder`.
   - Run: `$content-outline-builder`
   - Verify: `approved_outline` is returned.
2. Write the script by invoking `$content-draft-writer` with `approved_outline`.
   - Run: `$content-draft-writer`
   - Verify: `video_script` is returned.
3. Produce the video by invoking `$creative-media` with `video_script`.
   - Run: `$creative-media`
   - Verify: `video_asset` is a playable file.
4. Run `$publication-preflight` on the asset.
   - Run: `$publication-preflight`
   - Verify: `readiness_decision` is returned and nothing was uploaded.

## Outputs

- `readiness_decision` is returned and nothing was uploaded.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `approved_outline` is returned | Stop, read the output of `$content-outline-builder`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: `video_script` is returned | Re-invoke `$content-draft-writer` with the length limit stated. |
| Step 3 fails | The check did not hold: `video_asset` is a playable file | Check the tool error, adjust the script media, and re-invoke `$creative-media`. |
| Step 4 fails | The check did not hold: `readiness_decision` is returned and nothing was uploaded | Fix the cited issues in the script or asset and re-run `$publication-preflight`. |
<!-- spec:end -->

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
