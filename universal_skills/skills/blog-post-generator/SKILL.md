---
name: blog-post-generator
description: >-
  Research, outline, draft, verify, edit, and preflight a sourced blog post by
  composing the catalog's atomic research and content skills. Use when a user has
  supplied a topic, audience, objective, channel constraints, and publication
  requirements and wants a review-ready post; this workflow never publishes it.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'dffa95f469be95426fef57ba80808382777ccbfcf3e511d79fd39713d09d99c5'
  version: '1.9.0'
  author: Knuckles-Team
  domain: social-workflows
  skill_type: workflow
  requires: []
  agent: content-orchestrator
  team_config:
    name: blog-post-generator-team
    task_pattern: sourced blog post drafting and readiness review
    execution_mode: sequential
    specialist_ids:
      - web-search
      - content-outline-builder
      - content-draft-writer
      - citation-auditor
      - copy-editor
      - publication-preflight
  tags: [social, content, blog, research, editorial]
  concept: CONCEPT:SOCIAL-001
---

# Blog Post Generator Workflow

Compose the named atomic skills without adding editorial or publication logic here.

## Inputs

Provide the topic, audience, objective, channel and length constraints, voice guide,
citation style, publication requirements, and any approved sources or exclusions.

<!-- spec:begin -->
## Goal

Research, outline, draft, verify, edit, and preflight a sourced blog post by composing the catalog's atomic research and content skills.

## Steps

1. Gather sources by invoking `$web-search` with the workflow inputs.
   - Run: `$web-search`
   - Verify: `source_packet` lists sources that respect the approved sources and exclusions.
2. Build the outline by invoking `$content-outline-builder` with `source_packet`.
   - Run: `$content-outline-builder`
   - Verify: `approved_outline` fits the audience and length constraints.
3. Write the draft by invoking `$content-draft-writer` with the outline and sources.
   - Run: `$content-draft-writer`
   - Verify: `sourced_draft` cites sources from `source_packet`.
4. Audit citations by invoking `$citation-auditor` with `sourced_draft`.
   - Run: `$citation-auditor`
   - Verify: `citation_audit` flags any unsupported claim.
5. Edit the draft by invoking `$copy-editor` with the draft and audit.
   - Run: `$copy-editor`
   - Verify: `edited_draft` follows the voice guide.
6. Check readiness by invoking `$publication-preflight` with `edited_draft`.
   - Run: `$publication-preflight`
   - Verify: `readiness_decision` is recorded and the post was not published.

## Outputs

- `readiness_decision` is recorded and the post was not published.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `source_packet` lists sources that respect the approved sources and exclusions | Broaden the query terms or relax an exclusion and re-invoke `$web-search` |
| Step 2 fails | The check did not hold: `approved_outline` fits the audience and length constraints | Broaden the query terms or relax an exclusion and re-invoke `$web-search` |
| Step 3 fails | The check did not hold: `sourced_draft` cites sources from `source_packet` | Return the flagged claims to `$content-draft-writer` to cite or remove them |
| Step 4 fails | The check did not hold: `citation_audit` flags any unsupported claim | Return the flagged claims to `$content-draft-writer` to cite or remove them |
| Step 5 fails | The check did not hold: `edited_draft` follows the voice guide | Re-invoke `$copy-editor` with the explicit length constraint from the inputs |
| Step 6 fails | The check did not hold: `readiness_decision` is recorded and the post was not published | Add the missing item such as a disclosure and re-run `$publication-preflight` |
<!-- spec:end -->

### Step 0: web-search [skill: web-search]

Invoke `$web-search` with the workflow inputs.

Expected: `source_packet`

### Step 1: content-outline-builder [skill: content-outline-builder] [depends_on: Step 0]

Invoke `$content-outline-builder` with the workflow inputs and `source_packet`.

Expected: `approved_outline`

### Step 2: content-draft-writer [skill: content-draft-writer] [depends_on: Step 1]

Invoke `$content-draft-writer` with the workflow inputs, `source_packet`, and
`approved_outline`.

Expected: `sourced_draft`

### Step 3: citation-auditor [skill: citation-auditor] [depends_on: Step 2]

Invoke `$citation-auditor` with `sourced_draft` and `source_packet`.

Expected: `citation_audit`

### Step 4: copy-editor [skill: copy-editor] [depends_on: Step 3]

Invoke `$copy-editor` with `sourced_draft`, `citation_audit`, and the workflow inputs.

Expected: `edited_draft`

### Step 5: publication-preflight [skill: publication-preflight] [depends_on: Step 4]

Invoke `$publication-preflight` with `edited_draft`, `citation_audit`, and the
publication requirements.

Expected: `readiness_decision`

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Source packet is thin | Topic too narrow or exclusions too strict | Broaden the query terms or relax an exclusion and re-invoke `$web-search` |
| Citation audit flags claims | Draft states facts absent from the sources | Return the flagged claims to `$content-draft-writer` to cite or remove them |
| Edited draft breaks length limit | Copy edit expanded the text | Re-invoke `$copy-editor` with the explicit length constraint from the inputs |
| Preflight reports a missing requirement | Publication requirement not met | Add the missing item such as a disclosure and re-run `$publication-preflight` |

## Output

Return `edited_draft`, `citation_audit`, and `readiness_decision`. Do not publish,
schedule, send, or upload the post.

## Execution

- **Run first:** Step 0 — `$web-search`.
- **After Step 0:** Step 1 — `$content-outline-builder`.
- **After Step 1:** Step 2 — `$content-draft-writer`.
- **After Step 2:** Step 3 — `$citation-auditor`.
- **After Step 3:** Step 4 — `$copy-editor`.
- **After Step 4:** Step 5 — `$publication-preflight`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
