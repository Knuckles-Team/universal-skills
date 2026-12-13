---
name: copy-editor
description: >-
  Edit an existing draft for clarity, coherence, concision, grammar, terminology,
  and adherence to a supplied voice or style guide without changing its supported
  meaning. Use when a draft is factually settled and needs an editorial pass. Do not
  use to perform research, verify citations, add new factual claims, or publish the
  result.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'ec76e8eeea885507f56897968968e3771da055ec052aa88ee8e2faf3c3854ec8'
  version: '1.9.0'
  author: Knuckles-Team
  domain: content
  skill_type: skill
  tags: [content, editing, clarity, style, grammar]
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

<!-- spec:begin -->
## Goal

Edit an existing draft for clarity, coherence, concision, grammar, terminology, and adherence to a supplied voice or style guide without changing its supported meaning.

## Steps

1. Read the draft and the style guide before editing. Run `wc -w draft.md` and `ls`.
   - Run: `wc -w draft.md`
   - Verify: You know the voice rules and the sensitivity level.
2. Apply edits within the boundaries to a working copy. Run `cp draft.md draft.edited.md` first.
   - Run: `cp draft.md draft.edited.md`
   - Verify: The original file is unchanged.
3. Normalize terminology and conventions. Use `grep -n -i "<variant spelling>" draft.edited.md` for each inconsistent term.
   - Run: `grep -n -i "<variant spelling>" draft.edited.md`
   - Verify: Every variant resolves to one form.
4. Confirm citations and quotations survived intact. Run `diff <(grep -o "\[[^]]*\]" draft.md) <(grep -o "\[[^]]*\]" draft.edited.md)`.
   - Run: `diff <(grep -o "\[[^]]*\]" draft.md) <(grep -o "\[[^]]*\]" draft.edited.md)`
   - Verify: The diff is empty.
5. Write the change note listing structural edits, ambiguities, conflicts, and approvals needed. Run `grep -n -i "flag" change-note.md`.
   - Run: `grep -n -i "flag" change-note.md`
   - Verify: Every flagged factual concern is listed rather than rewritten.

## Outputs

- Every flagged factual concern is listed rather than rewritten.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: You know the voice rules and the sensitivity level | List the conflict in the change note and ask for a ruling before changing |
| Step 2 fails | The check did not hold: The original file is unchanged | Stop, read the output of `cp draft.md draft.edited.md`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: Every variant resolves to one form | Stop, read the output of `grep -n -i "<variant spelling>" draft.edited.md`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: The diff is empty | Stop, read the output of `diff <(grep -o "\[[^]]*\]" draft.md) <(grep -o "\[[^]]*\]" draft.edited.md)`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: Every flagged factual concern is listed rather than rewritten | Stop, read the output of `grep -n -i "flag" change-note.md`, fix the input it names and run the step again. |
<!-- spec:end -->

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
