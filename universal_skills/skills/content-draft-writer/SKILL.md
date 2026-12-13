---
name: content-draft-writer
description: >-
  Write a complete first draft from an approved outline, source packet, audience,
  and voice constraints while preserving claim-to-source traceability. Use when the
  structure and evidence are settled and a user needs prose ready for editorial
  review. Do not use for source research, substantive fact verification, final copy
  editing, or publication.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '747038d45a9655f7ae8b699303eedd653f448859be5ff089612826239eb6cd54'
  version: '1.9.0'
  author: Knuckles-Team
  domain: content
  skill_type: skill
  tags: [content, drafting, writing, editorial, citations]
---

# Content Draft Writer

Write one draft that follows the approved outline. Do not silently expand scope or
turn unresolved outline items into confident assertions.

## Inputs

Require the approved outline, audience, format, target length, voice guide, source
packet, and citation style. State any missing constraint before drafting.

## Drafting contract

- Preserve the outline's thesis and section intent unless a contradiction makes it
  impossible; flag that contradiction instead of redesigning the piece silently.
- Attach source identifiers to factual claims as they are drafted.
- Distinguish sourced fact, attributed opinion, analysis, and prediction.
- Use quotations only when supplied or verified, and keep attribution intact.
- Do not fabricate statistics, examples, testimonials, links, or citations.
- Match the requested audience knowledge, vocabulary, tone, format, and length.

<!-- spec:begin -->
## Goal

Write a complete first draft from an approved outline, source packet, audience, and voice constraints while preserving claim-to-source traceability.

## Steps

1. Confirm all required inputs are present: outline, audience, format, length, voice guide, source packet, citation style. Run `ls` on the supplied files.
   - Run: `ls`
   - Verify: Every missing item is stated to the user before drafting.
2. Draft each section in outline order, attaching source identifiers as you write.
   - Run: `grep -c "\[S[0-9]*\]" draft.md`
   - Verify: Each factual sentence carries an ID found by `grep -c "\[S[0-9]*\]" draft.md` or the citation style in use.
3. Mark unresolved or weakly supported claims in place instead of asserting them. Run `grep -n "TOD[O]\|UNSOURCED" draft.md`.
   - Run: `grep -n "TOD[O]\|UNSOURCED" draft.md`
   - Verify: Every flagged item also appears in the editorial ledger.
4. Check length and format against the target. Run `wc -w draft.md`.
   - Run: `wc -w draft.md`
   - Verify: The count is within the requested range.
5. Append the editorial ledger and stop at the reviewable draft. Run `grep -n "^## " draft.md` to find the ledger.
   - Run: `grep -n "^## " draft.md`
   - Verify: The ledger lists unresolved claims, deviations, missing assets, word count, and citation assumptions, and that nothing was published.

## Outputs

- The ledger lists unresolved claims, deviations, missing assets, word count, and citation assumptions, and that nothing was published.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Every missing item is stated to the user before drafting | Leave the claim out or flag it in the ledger; do not invent a statistic or citation |
| Step 2 fails | The check did not hold: Each factual sentence carries an ID found by `grep -c "\[S[0-9]*\]" draft.md` or the citation style in use | Draft as outlined, record the contradiction in the ledger deviations, and ask for a revised outline |
| Step 3 fails | The check did not hold: Every flagged item also appears in the editorial ledger | Stop, read the output of `grep -n "TOD[O]\|UNSOURCED" draft.md`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: The count is within the requested range | Trim to the outline's section purposes and list cut material in the ledger |
| Step 5 fails | The check did not hold: The ledger lists unresolved claims, deviations, missing assets, word count, and citation assumptions, and that nothing was published | Stop, read the output of `grep -n "^## " draft.md`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| A needed fact has no source in the packet | Source packet incomplete | Leave the claim out or flag it in the ledger; do not invent a statistic or citation |
| Outline sections conflict | Thesis and section intent contradict | Draft as outlined, record the contradiction in the ledger deviations, and ask for a revised outline |
| Draft exceeds target length | Scope grew during writing | Trim to the outline's section purposes and list cut material in the ledger |

## Output

Return the draft followed by a compact editorial ledger containing:

- Unresolved or weakly supported claims.
- Deviations from the outline and why they were necessary.
- Missing assets, links, permissions, or subject-matter review.
- Approximate word count and citation-style assumptions.

Stop at a reviewable first draft. Do not publish, schedule, or send it.
