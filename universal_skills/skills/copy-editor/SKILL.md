---
name: copy-editor
domain: content
skill_type: skill
description: >-
  Edit an existing draft for clarity, coherence, concision, grammar, terminology,
  and adherence to a supplied voice or style guide without changing its supported
  meaning. Use when a draft is factually settled and needs an editorial pass. Do not
  use to perform research, verify citations, add new factual claims, or publish the
  result.
license: MIT
tags: [content, editing, clarity, style, grammar]
metadata:
  spec_digest: '8b5effd243b02f2a9a5a85d43525877c6f4876cc2ce72e562b0da01e339ec60e'
  version: '1.7.0'
  author: Knuckles-Team
---

# Copy Editor

Improve the supplied draft while preserving its intent, evidence, citations, and
authorial constraints.

## Editing boundaries

- Correct grammar, spelling, punctuation, syntax, repetition, ambiguity, and weak transitions.
- Normalize terminology, capitalization, headings, lists, and style-guide conventions.
- Tighten prose without deleting necessary qualifications or uncertainty.
- Preserve citation anchors and quoted meaning. Never "improve" a quotation.
- Flag suspected factual, legal, medical, financial, or policy problems rather than
  resolving them through unsourced rewriting.
- Do not add claims, examples, statistics, endorsements, or links not present in the draft.

## Steps

1. Read the draft and the style guide before editing.
   Run `wc -w draft.md` and `ls`. Verify that you know the voice rules and the sensitivity level.
2. Apply edits within the boundaries to a working copy.
   Run `cp draft.md draft.edited.md` first. Verify that the original file is unchanged.
3. Normalize terminology and conventions.
   Use `grep -n -i "<variant spelling>" draft.edited.md` for each inconsistent term. Verify that every variant resolves to one form.
4. Confirm citations and quotations survived intact.
   Run `diff <(grep -o "\[[^]]*\]" draft.md) <(grep -o "\[[^]]*\]" draft.edited.md)`. Verify that the diff is empty.
5. Write the change note listing structural edits, ambiguities, conflicts, and approvals needed.
   Run `grep -n -i "flag" change-note.md`. Verify that every flagged factual concern is listed rather than rewritten.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Citation anchors changed after editing | Over-aggressive rewriting | Restore them from `draft.md` and redo the edit around the anchor |
| Draft states a doubtful fact | Possible factual or legal error | Flag it in the change note for the author and leave the sentence unchanged |
| Style guide conflicts with the author's voice | Competing rules | List the conflict in the change note and ask for a ruling before changing |

## Output

Return the edited draft and a short change note covering material structural edits,
unresolved ambiguities, style-guide conflicts, and items requiring author or subject-
matter approval. For high-sensitivity text, show proposed changes without overwriting
the source unless the user explicitly requests an in-place edit.

<!-- spec:begin -->
## Goal

Edit a draft for clarity, coherence, grammar, and style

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
- none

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
