---
name: newsletter-automation
description: >-
  Research, outline, draft, verify, and edit a sourced newsletter issue, then run
  a final readiness check. Use when a user has supplied a topic, audience, and
  publication requirements and wants a review-ready issue; this workflow never
  sends or schedules it.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'e7dd50f80f2408fb26fa7f2b49f13dbf5d01e50972bbba972df8533c76342e30'
  version: '1.9.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: social-workflows
  requires: []
  agent: content-orchestrator
  team_config:
    name: newsletter-automation-team
    task_pattern: sourced newsletter issue drafting and readiness review
    execution_mode: sequential
    specialist_ids:
      - web-search
      - content-outline-builder
      - content-draft-writer
      - citation-auditor
      - copy-editor
      - publication-preflight
  tags: [social, content, newsletter, editorial]
  concept: CONCEPT:SOCIAL-001
---

# Newsletter Automation Workflow

Compose the named atomic skills without adding sending or scheduling logic
here.

## Inputs

Provide the topic, audience, objective, voice guide, citation style, and
publication requirements.

<!-- spec:begin -->
## Goal

Research, outline, draft, verify, and edit a sourced newsletter issue, then run a final readiness check.

## Steps

1. Invoke `$web-search` with the topic and audience.
   - Run: `$web-search`
   - Verify: The result contains a non-empty `source_packet`.
2. Invoke `$content-outline-builder` with the workflow inputs and `source_packet`.
   - Run: `$content-outline-builder`
   - Verify: The result contains a non-empty `approved_outline`.
3. Invoke `$content-draft-writer` with the inputs, `source_packet` and `approved_outline`.
   - Run: `$content-draft-writer`
   - Verify: The result contains a non-empty `sourced_draft`.
4. Invoke `$citation-auditor` with `sourced_draft` and `source_packet`.
   - Run: `$citation-auditor`
   - Verify: The result contains a non-empty `citation_audit`.
5. Invoke `$copy-editor` with `sourced_draft`, `citation_audit` and the inputs.
   - Run: `$copy-editor`
   - Verify: The result contains a non-empty `edited_draft`.
6. Invoke `$publication-preflight` with `edited_draft`, `citation_audit` and the publication requirements.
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
| Step 1 fails | The check did not hold: The result contains a non-empty `source_packet` | Stop, read the output of `$web-search`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: The result contains a non-empty `approved_outline` | Stop, read the output of `$content-outline-builder`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: The result contains a non-empty `sourced_draft` | Re-invoke `$content-draft-writer` with `source_packet` and `approved_outline` |
| Step 4 fails | The check did not hold: The result contains a non-empty `citation_audit` | Replace flagged links using `$web-search` and re-run `$citation-auditor` |
| Step 5 fails | The check did not hold: The result contains a non-empty `edited_draft` | Replace flagged links using `$web-search` and re-run `$citation-auditor` |
| Step 6 fails | The check did not hold: The result contains a non-empty `readiness_decision` | Fix the items listed in `readiness_decision` and re-run `$publication-preflight` |
<!-- spec:end -->

### Step 0: web-search [skill: web-search]

Invoke `$web-search` with the workflow inputs.

Expected: `source_packet`

### Step 1: content-outline-builder [skill: content-outline-builder] [depends_on: Step 0]

Invoke `$content-outline-builder` with the workflow inputs and
`source_packet`.

Expected: `approved_outline`

### Step 2: content-draft-writer [skill: content-draft-writer] [depends_on: Step 1]

Invoke `$content-draft-writer` with the workflow inputs,
`source_packet`, and `approved_outline`.

Expected: `sourced_draft`

### Step 3: citation-auditor [skill: citation-auditor] [depends_on: Step 2]

Invoke `$citation-auditor` with `sourced_draft` and `source_packet`.

Expected: `citation_audit`

### Step 4: copy-editor [skill: copy-editor] [depends_on: Step 3]

Invoke `$copy-editor` with `sourced_draft`, `citation_audit`, and the
workflow inputs.

Expected: `edited_draft`

### Step 5: publication-preflight [skill: publication-preflight] [depends_on: Step 4]

Invoke `$publication-preflight` with `edited_draft`,
`citation_audit`, and the publication requirements.

Expected: `readiness_decision`

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Draft cites claims absent from the packet | Sources were not passed to the writer | Re-invoke `$content-draft-writer` with `source_packet` and `approved_outline` |
| Citation audit flags dead links | Sources moved | Replace flagged links using `$web-search` and re-run `$citation-auditor` |
| Preflight blocks the issue | Publication requirements unmet | Fix the items listed in `readiness_decision` and re-run `$publication-preflight` |

## Output

Return `edited_draft`, `citation_audit`, and `readiness_decision`. Do not send
or schedule the issue.

## Execution

- **Run first:** Step 0 — `$web-search`.
- **After level 0:** Step 1 — `$content-outline-builder`.
- **After level 1:** Step 2 — `$content-draft-writer`.
- **After level 2:** Step 3 — `$citation-auditor`.
- **After level 3:** Step 4 — `$copy-editor`.
- **After level 4:** Step 5 — `$publication-preflight`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
