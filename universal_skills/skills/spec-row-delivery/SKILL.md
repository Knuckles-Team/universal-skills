---
name: spec-row-delivery
description: >-
  Deliver one tracked specification row as a change proposal from a delivery
  assignment run. Use when a spec row needs implementation, a run must follow
  the delivery procedure, or a report state is needed for the assignment record.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'c28e21ff59bdf11004b9abf5bfeb038bb5066f0185f106691fa89f9a3c973b31'
  version: '1.9.0'
  domain: development
  skill_type: skill
  tags: [spec-driven-development, delivery, proposal, workflow]
---

# Spec Row Delivery

A delivery assignment run (Meristem) loads this skill to deliver one spec row as
one change proposal. The run follows the procedure below and never merges,
edits the spec, or skips gates.

<!-- spec:begin -->
## Goal

Deliver one tracked specification row as a change proposal from a delivery assignment run.

## Steps

1. Read the row from the tracked spec and its plan section. Read all contracts in `contracts/` that the row references.
   - Run: `contracts/`
   - Verify: The row has a stable ID, an owner and a requirement description.
2. Search the existing code under `universal_skills/` and `tests/` for the behaviour the row describes before writing any new code.
   - Run: `universal_skills/`
   - Verify: The search covers at least the skill folders and tests directory.
3. Implement the row with a test bound to its row ID using the pattern `mark.spec("<row-id>")` in the test source.
   - Run: `mark.spec("<row-id>")`
   - Verify: The test exists in the same pull request as the implementation.
4. Commit the change with the `Spec: <row-id>` trailer directly above the `Co-Authored-By:` line.
   - Run: `Spec: <row-id>`
   - Verify: The commit message carries the trailer.
5. Run the gates the change touches by invoking `pre-commit run --all-files`.
   - Run: `pre-commit run --all-files`
   - Verify: Every hook passes and resolve failures before proceeding.
6. End with one report state: `progress`, `waiting`, `ready`, `blocked`, `failed` or `dropped`. Record the state and the row ID in the assignment record.
   - Run: `progress`
   - Verify: The state is one of the six allowed values.
7. Resolve a review thread when the thread's finding is fixed by calling `act` with the resolution tool and the thread id.
   - Run: `act`
   - Verify: The thread status reflects the fix.
8. Post one reply with a reason when a reviewer suggestion is declined. Call `act` with the reply tool and the suggestion id and the single-line reason.
   - Run: `act`
   - Verify: The reply contains only the reason.
9. Stop work on an automated reviewer after a received `stop_addressing` verdict.
   - Run: `stop_addressing`
   - Verify: No further replies or actions are sent.

## Outputs

- No further replies or actions are sent.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The row has a stable ID, an owner and a requirement description | Amend the commit with `git commit --amend` and add the trailer. |
| Step 2 fails | The check did not hold: The search covers at least the skill folders and tests directory | Write new code bounded by the test; the search step is satisfied. |
| Step 3 fails | The check did not hold: The test exists in the same pull request as the implementation | Stop, read the output of `mark.spec("<row-id>")`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: The commit message carries the trailer | Amend the commit with `git commit --amend` and add the trailer. |
| Step 5 fails | The check did not hold: Every hook passes and resolve failures before proceeding | Stop, read the output of `pre-commit run --all-files`, fix the input it names and run the step again. |
| Step 6 fails | The check did not hold: The state is one of the six allowed values | Stop, read the output of `progress`, fix the input it names and run the step again. |
| Step 7 fails | The check did not hold: The thread status reflects the fix | Fix the reported issue and resolve the thread before continuing. |
| Step 8 fails | The check did not hold: The reply contains only the reason | Post a single-line reply with the reason, then continue. |
| Step 9 fails | The check did not hold: No further replies or actions are sent | Stop work immediately; record `blocked` state and do not reply. |
<!-- spec:end -->

## Forbidden actions

- **Merge.** Never merge the change into any branch.
- **Auto-merge arming.** Never configure the repository or pull request to
  auto-merge.
- **Spec edit.** Never edit the tracked `spec.md`, `plan.md`, `test-spec.md`,
  `tasks.md` or any checklist file.
- **Skipped gate.** Never run a gate with `--skip` or any flag that avoids a
  required check.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `Spec:` trailer missing from commit | Commit message not checked | Amend the commit with `git commit --amend` and add the trailer. |
| Pre-commit gate fails | Lint, format or test failure | Fix the failure, re-run the gate, and re-commit with the trailer. |
| Review thread unresolved | Finding not addressed | Fix the reported issue and resolve the thread before continuing. |
| Review suggestion declined | Inappropriate suggestion | Post a single-line reply with the reason, then continue. |
| `stop_addressing` verdict | Verdict received from reviewer | Stop work immediately; record `blocked` state and do not reply. |
| No existing code matches | New behaviour required | Write new code bounded by the test; the search step is satisfied. |
