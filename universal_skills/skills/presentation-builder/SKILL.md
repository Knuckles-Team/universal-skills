---
name: presentation-builder
skill_type: workflow
description: >-
  Outline and draft the talk track, render it as Marp presentation slides, and
  run a final readiness check. Use when a user has supplied a topic, audience,
  and voice constraints and wants review-ready slides; this workflow never
  publishes or presents it.
domain: social-workflows
license: MIT
requires: []
agent: content-orchestrator
team_config:
  name: presentation-builder-team
  task_pattern: sourced slide-deck drafting and readiness review
  execution_mode: sequential
  specialist_ids:
    - content-outline-builder
    - content-draft-writer
    - marp-presentations
    - publication-preflight
tags: [social, content, presentation, editorial]
concept: CONCEPT:SOCIAL-001
metadata:
  spec_digest: 'eb207e85a76b7fb004cb2a7a392039aace77eb213f72c28dc786a7fbd878792f'
  version: '1.7.0'
  author: Knuckles-Team
---

# Presentation Builder Workflow

Compose the named atomic skills without adding new slide-rendering logic here.

## Inputs

Provide the topic, audience, objective, length constraints, and voice guide.

## Steps

1. Build the outline with `$content-outline-builder` from the topic, audience, objective, length and voice guide. Verify that `approved_outline` is produced and covers every stated objective.
2. Draft the talk track with `$content-draft-writer` using the inputs and `approved_outline`. Verify that `talk_track_draft` follows the outline order and the voice guide.
3. Render the slides with `$marp-presentations` from `talk_track_draft` and `approved_outline`. Verify that `slide_deck` has a slide for each outline section.
4. Run the readiness check with `$publication-preflight` on `slide_deck`. Verify that `readiness_decision` is returned and that nothing was published.

### Step 0: content-outline-builder [skill: content-outline-builder]

Invoke `$content-outline-builder` with the workflow inputs.

Expected: `approved_outline`

### Step 1: content-draft-writer [skill: content-draft-writer] [depends_on: Step 0]

Invoke `$content-draft-writer` with the workflow inputs and
`approved_outline` to draft the talk track.

Expected: `talk_track_draft`

### Step 2: marp-presentations [skill: marp-presentations] [depends_on: Step 1]

Invoke `$marp-presentations` with `talk_track_draft` and
`approved_outline` to render the Marp slide deck.

Expected: `slide_deck`

### Step 3: publication-preflight [skill: publication-preflight] [depends_on: Step 2]

Invoke `$publication-preflight` with `slide_deck` and the publication
requirements.

Expected: `readiness_decision`

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Outline is rejected | The inputs lack a clear objective or length | Collect the missing topic, audience or length inputs and re-run `$content-outline-builder`. |
| Slides overflow or lose structure | The draft sections are too long for one slide | Split the long sections in `talk_track_draft` and re-run `$marp-presentations`. |
| Preflight blocks the deck | A publication requirement is not met | Fix the cited item in `slide_deck` and re-run `$publication-preflight`; do not publish. |

## Output

Return `slide_deck` and `readiness_decision`. Do not publish or present it.

## Execution

- **Run first:** Step 0 — `$content-outline-builder`.
- **After level 0:** Step 1 — `$content-draft-writer`.
- **After level 1:** Step 2 — `$marp-presentations`.
- **After level 2:** Step 3 — `$publication-preflight`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Outline, draft, and render Marp presentation slides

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
