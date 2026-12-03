---
name: podcast-show-notes
description: >-
  Outline, draft, and edit show notes from a supplied episode transcript, then
  run a final readiness check. Use when a user has an approved transcript,
  audience, and voice constraints and wants review-ready show notes; this
  workflow never publishes or uploads them.
license: MIT
metadata:
  version: '1.7.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: social-workflows
  requires: []
  agent: content-orchestrator
  team_config:
    name: podcast-show-notes-team
    task_pattern: transcript-sourced show-notes drafting and readiness review
    execution_mode: sequential
    specialist_ids:
      - content-outline-builder
      - content-draft-writer
      - copy-editor
      - publication-preflight
  tags: [social, content, podcast, editorial]
  concept: CONCEPT:SOCIAL-001
---

# Podcast Show Notes Workflow

Compose the named atomic skills without adding transcription logic here.

## Inputs

Provide the episode transcript, audience, voice guide, and publication
requirements.

## Steps

1. Invoke `$content-outline-builder` with the workflow inputs and the episode transcript. Verify that the result contains a non-empty `approved_outline`.
2. Invoke `$content-draft-writer` with the inputs, transcript and `approved_outline`. Verify that the result contains a non-empty `show_notes_draft`.
3. Invoke `$copy-editor` with `show_notes_draft` and the inputs. Verify that the result contains a non-empty `edited_show_notes`.
4. Invoke `$publication-preflight` with `edited_show_notes` and the publication requirements. Verify that the result contains a non-empty `readiness_decision`.

### Step 0: content-outline-builder [skill: content-outline-builder]

Invoke `$content-outline-builder` with the workflow inputs and the
episode transcript.

Expected: `approved_outline`

### Step 1: content-draft-writer [skill: content-draft-writer] [depends_on: Step 0]

Invoke `$content-draft-writer` with the workflow inputs, the episode
transcript, and `approved_outline`.

Expected: `show_notes_draft`

### Step 2: copy-editor [skill: copy-editor] [depends_on: Step 1]

Invoke `$copy-editor` with `show_notes_draft` and the workflow
inputs.

Expected: `edited_show_notes`

### Step 3: publication-preflight [skill: publication-preflight] [depends_on: Step 2]

Invoke `$publication-preflight` with `edited_show_notes` and the
publication requirements.

Expected: `readiness_decision`

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Outline misses topics | Transcript truncated or empty | Check the transcript length with `wc -w` on the source file and re-invoke `$content-outline-builder` with the complete text |
| Notes drift from the transcript | Writer ran without the transcript | Re-invoke `$content-draft-writer` with the transcript and `approved_outline` |
| Preflight blocks the notes | Publication requirements unmet | Fix the items listed in `readiness_decision` and re-run `$publication-preflight` |

## Output

Return `edited_show_notes` and `readiness_decision`. Do not publish or upload
them.

## Execution

- **Run first:** Step 0 — `$content-outline-builder`.
- **After level 0:** Step 1 — `$content-draft-writer`.
- **After level 1:** Step 2 — `$copy-editor`.
- **After level 2:** Step 3 — `$publication-preflight`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
