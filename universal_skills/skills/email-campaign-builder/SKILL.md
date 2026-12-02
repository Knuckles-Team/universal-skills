---
name: email-campaign-builder
skill_type: workflow
description: >-
  Outline, draft, and edit sourced email campaign copy, then run a final
  readiness check. Use when a user has supplied a campaign objective, audience,
  and voice constraints and wants review-ready campaign copy; this workflow
  never sends or schedules the campaign.
domain: social-workflows
license: MIT
requires: []
agent: content-orchestrator
team_config:
  name: email-campaign-builder-team
  task_pattern: sourced email campaign copy drafting and readiness review
  execution_mode: sequential
  specialist_ids:
    - content-outline-builder
    - content-draft-writer
    - copy-editor
    - publication-preflight
tags: [social, content, email, editorial]
concept: CONCEPT:SOCIAL-001
metadata:
  spec_digest: '8d043eb13923fd9858bf56b6fd93e717400ac96d1b3377a1f4e7fe47c3832df8'
  version: '1.7.0'
  author: Knuckles-Team
---

# Email Campaign Builder Workflow

Compose the named atomic skills without adding sending or scheduling logic
here.

## Inputs

Provide the campaign objective, audience segment, voice guide, and publication
requirements.

## Steps

1. Build the outline with `$content-outline-builder` using the campaign objective and audience. Verify that `approved_outline` is non-empty and matches the objective.
2. Draft the campaign with `$content-draft-writer` using `approved_outline`. Verify that `campaign_draft` follows the voice guide.
3. Edit the draft with `$copy-editor`. Verify that `edited_campaign` is returned with the edits applied.
4. Run `$publication-preflight` on `edited_campaign`. Verify that `readiness_decision` is recorded and that the campaign was neither sent nor scheduled.

### Step 0: content-outline-builder [skill: content-outline-builder]

Invoke `$content-outline-builder` with the workflow inputs.

Expected: `approved_outline`

### Step 1: content-draft-writer [skill: content-draft-writer] [depends_on: Step 0]

Invoke `$content-draft-writer` with the workflow inputs and
`approved_outline`.

Expected: `campaign_draft`

### Step 2: copy-editor [skill: copy-editor] [depends_on: Step 1]

Invoke `$copy-editor` with `campaign_draft` and the workflow inputs.

Expected: `edited_campaign`

### Step 3: publication-preflight [skill: publication-preflight] [depends_on: Step 2]

Invoke `$publication-preflight` with `edited_campaign` and the
publication requirements.

Expected: `readiness_decision`

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Draft drifts from the voice guide | Voice guide omitted from the inputs | Re-invoke `$content-draft-writer` with the voice guide and `approved_outline`. |
| `readiness_decision` blocks the campaign | Preflight found missing publication requirements | Fix the cited items via `$copy-editor` and rerun `$publication-preflight`. |
| Campaign was sent unintentionally | Sending logic added to the workflow | Remove the sending step, because this workflow only returns `edited_campaign` and `readiness_decision`. |

## Output

Return `edited_campaign` and `readiness_decision`. Do not send or schedule the
campaign.

## Execution

- **Run first:** Step 0 — `$content-outline-builder`.
- **After level 0:** Step 1 — `$content-draft-writer`.
- **After level 1:** Step 2 — `$copy-editor`.
- **After level 2:** Step 3 — `$publication-preflight`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Draft and preflight review-ready email campaign copy

## Steps

1. Initialize academic-alpha-scanner
   - Run: `academic-alpha-scanner.setup`
   - Verify: All inputs available
2. Execute academic-alpha-scanner
   - Run: `academic-alpha-scanner.execute`
   - Verify: Output produced
3. Verify academic-alpha-scanner results
   - Run: `academic-alpha-scanner.verify`
   - Verify: Success criteria met
4. Complete step 1 of agent-browser
   - Run: `agent-browser.step_1`
   - Verify: Step 1 completes successfully
5. Complete step 2 of agent-browser
   - Run: `agent-browser.step_2`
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
| Step 4 fails | The check did not hold: Step 1 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
<!-- spec:end -->
