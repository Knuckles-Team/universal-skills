---
name: spec-red-team
description: >-
  Independent adversarial review of one spec directory before it is READY.
  Use when you are not the spec's author and must run readiness step 9: check
  rows against the cited code, challenge failure-mode n/a reasons, verify
  research cites, hunt contradictions in four scopes, and close each finding
  as R-n in research.md Review.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'cf330059863c3c9d22f99cf9024d23039283ff1f12f9159c343b5fe1bf13cc3e'
  version: '1.9.0'
  domain: development
  skill_type: skill
  tags: [spec-driven-development, review, readiness, red-team]
---

# Spec red team

The spec standard's readiness formula ends with an adversarial review. A
reviewer who is not the author attacks one spec directory, finds what is
wrong, closes every finding and records it. This skill is that review. The
authoring side of the formula is in the `speckit-plan` skill.

Read the [spec standard](https://github.com/Knuckles-Team/pipelines/blob/main/reference/spec-standard.md)
section "Spec readiness" first. The gate checks the structure. You judge the
truth of the content.

## Independence

- You must not be the author. Read the `Author:` line of `research.md`.
- Your `Reviewer:` line must differ from the `Author:` line and must not be `pending`.
- You edit files in the spec directory only. You never stage, commit, stash, push or reset.

## Attacks

Sample at least 25% of the rows. Also take every row whose `Refuses:` clause is
not `none` and every row with a `Lifecycle:` clause.

1. **Code truth.** Open each cited `file:line`. The Trigger must really start
   the behaviour. The Outcome must be the observable result the code produces.
   Every refusal code must be declared in the code and reachable from this
   row's path. A refusal the code emits on this path but the row omits is a
   finding.
2. **Invented behaviour.** A clause that states something neither the code nor
   the row's cited source states is a finding.
3. **Failure-mode matrix.** In `test-spec.md` `## Failure modes`, each `n/a:`
   reason must be true. Suspect these first: a row that writes state with
   `n/a` for partial failure, a served method with `n/a` for the authz
   boundary, and a persisted type with `n/a` for migration. A cited covering
   row must really cover that failure.
4. **Research.** Each Grounding entry cites a real line or row ID. No
   assumption is secretly open. Each gap sweep answer is true.
5. **Contradictions.** Search all four scopes: other rows of this repository,
   the cross-repository row index (`pipelines-hook spec-id-index`), the
   repository and organization constitution, and the
   [ecosystem boundaries](https://github.com/Knuckles-Team/pipelines/blob/main/reference/ecosystem-boundaries.md).
6. **Public text.** Sentences have 20 words or fewer. No internal host, IP
   address, local path or internal tool name appears.

## Closing findings

Close each finding in one of two ways:

- Fix the spec text from the code, and close the finding by the row ID you fixed.
- Record a decision `D-n` under `## Decisions` in `research.md`, and close with it.

Then fill `## Review`:

```markdown
## Review

- Author: <the author's label>
- Reviewer: <your label, different from the Author line>
- R-1: <finding>. Closed by: <row ID of this spec>
- R-2: <finding>. Closed by: decided D-3
```

Never leave an `R-n` open. If you truly found nothing, write an `R-1` that
states what you checked, and close it by the row it concerns.

<!-- spec:begin -->
## Goal

Attack one spec directory as its independent reviewer, close every finding by a row or a decision, and record the review in research.md.

## Steps

1. Confirm you are not the author by reading the `Author:` line of the spec's research.md.
   - Run: `grep -n '^- Author:' specs/<dir>/research.md`
   - Verify: The Author line names a different agent or person than you.
2. Read the spec standard section "Spec readiness" and the change to the spec directory.
   - Run: `git diff <base> -- specs/<dir>`
   - Verify: You can list every row the change adds or edits, and its Trigger, Outcome, Refuses and Depends clauses.
3. Check code truth for at least a quarter of the rows and for every row with a refusal code or a lifecycle.
   - Run: `git grep -n '<REFUSAL_CODE>'`
   - Verify: Each sampled Trigger starts the behaviour at the cited line, each Outcome is observable there, and each refusal code is declared and reachable.
4. Challenge every `n/a:` cell of the `## Failure modes` matrix in test-spec.md.
   - Run: `sed -n '/^## Failure modes/,$p' specs/<dir>/test-spec.md`
   - Verify: Each `n/a:` reason is true, and each cited covering row really covers that failure.
5. Verify research.md Grounding cites, closed assumptions, gap sweep answers and the four contradiction scopes.
   - Run: `pipelines-hook spec-id-index`
   - Verify: Every cite resolves, no assumption is secretly open, and same-repo, cross-repo-index, constitution and ecosystem-boundaries were each searched.
6. Write `## Review` with a `Reviewer:` line and one `R-n` line per finding, each closed by a row ID or `decided D-n`.
   - Run: `grep -n '^- R-[0-9]' specs/<dir>/research.md`
   - Verify: Every `R-n` line ends with `Closed by: <row ID>` or `Closed by: decided D-n`, and none is open.
7. Run the readiness gate in blocking mode on the reviewed directory.
   - Run: `PIPELINES_READINESS_BLOCKING=1 pipelines-hook spec-standard`
   - Verify: The output holds no `READY-` finding for `specs/<dir>`.

## Outputs

- `## Review` in research.md names a Reviewer different from the Author, and every `R-n` line ends in `Closed by:`.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The Author line names a different agent or person than you | Stop and hand the review to another agent; an author never reviews its own spec. |
| Step 2 fails | The check did not hold: You can list every row the change adds or edits, and its Trigger, Outcome, Refuses and Depends clauses | Fetch the base branch with `git fetch origin`, then read the diff against `origin/main`. |
| Step 3 fails | The check did not hold: Each sampled Trigger starts the behaviour at the cited line, each Outcome is observable there, and each refusal code is declared and reachable | Record a finding, correct the row text from the code, and close the finding by that row ID. |
| Step 4 fails | The check did not hold: Each `n/a:` reason is true, and each cited covering row really covers that failure | Replace the false cell with a covering row ID, or add the missing row, then record the finding. |
| Step 5 fails | The check did not hold: Every cite resolves, no assumption is secretly open, and same-repo, cross-repo-index, constitution and ecosystem-boundaries were each searched | Add the missing cite or `C-n` line with its resolution, or record a decision `D-n` and close with it. |
| Step 6 fails | The check did not hold: Every `R-n` line ends with `Closed by: <row ID>` or `Closed by: decided D-n`, and none is open | Close the open finding by fixing a row or recording a `D-n` under `## Decisions`. |
| Step 7 fails | The check did not hold: The output holds no `READY-` finding for `specs/<dir>` | Read the named finding, fix the element it names, and run `pipelines-hook spec-standard` again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| `READY-REVIEW-REVIEWER` | The Reviewer line is missing, `pending` or equal to the Author line | Write your own label on the `Reviewer:` line. |
| `READY-REVIEW-OPEN` | An `R-n` line lacks `Closed by:` with a row ID or `decided D-n` | Fix a row or record a `D-n`, then close the line with it. |
| A cited line does not hold the behaviour | The code moved or the row was written from memory | Correct the row from the code, and cite the real line. |
