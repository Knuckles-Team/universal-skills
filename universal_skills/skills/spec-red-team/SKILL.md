---
name: spec-red-team
domain: development
skill_type: skill
description: "Adversarially review a spec as an independent agent: hunt assumptions, gaps, contradictions and untestable rows, and record findings R-n. Use when a spec has finished spec-readiness steps 1 to 8, and run it as an agent that did not author the spec."
license: MIT
tags: [spec, review, readiness]
metadata:
  version: '1.0.0'
---

# spec-red-team

You must not be the author. Read the spec files, `research.md` and the rows only; do not edit rows.

## Steps

1. Check the assumptions: find each claim a row or section relies on that no `A-n` entry or citation covers, and confirm with `git grep -n "<claim>"`.
2. Check the rows for gaps: find a missing trigger, a second outcome, an unnamed refusal code, an empty or false matrix cell, or a missing caller or consumer, and confirm against `pipelines-hook spec-standard`.
3. Check for contradictions: compare each row with the same-repository rows, the cross-repository index from `pipelines-hook spec-id-index`, the constitution and `ecosystem-boundaries.md`, and confirm each hit by its row ID.
4. Check testability: find a row whose outcome no test can observe or whose bound test cannot fail, and confirm with `sed -n` on the bound test.
5. Check the lifecycles: find an unnamed state machine, a missing edge or an unlisted illegal pair, and confirm in `data-model.md`.
6. Check the grounding: open each cited `file:line` with `sed -n`, and confirm it says what the entry claims.

## Output format

Append to `research.md` `## Review`, keeping `Author:` and setting `Reviewer:` to your own agent name:

```text
- R-1: <finding, with the row or section>. Closed by: <row ID | decided D-n>
```

The author closes each finding with a row change or a decision; an unclosed `R-n` is gate `READY-REVIEW-OPEN`. If you find nothing, say so in one `R-0` line and still name yourself as `Reviewer:`.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| `READY-SECTION` line | A research section is missing or empty | Fill the named section from `templates/spec/research.md` in the pipelines repository |
| `READY-FM-CELL` line | A matrix cell is empty | Write a covering row ID or `n/a: <reason>` in that cell |
| `READY-REVIEW-OPEN` line | A finding has no closure | Add `Closed by: <row ID>` or `decided D-n` to the `R-n` line |
