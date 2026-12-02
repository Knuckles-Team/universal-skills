---
name: spec-row-delivery
description: >-
  Deliver one tracked specification row as a change proposal from a delivery
  assignment run. Use when a spec row needs implementation, a run must follow
  the delivery procedure, or a report state is needed for the assignment record.
license: MIT
metadata:
  spec_digest: 'e348be29eb02a62ff70bb5571169f15979979732263737306bcd291910962c20'
  version: '1.7.0'
  domain: development
  skill_type: skill
  tags: [spec-driven-development, delivery, proposal, workflow]
---

# Spec Row Delivery

A delivery assignment run (Meristem) loads this skill to deliver one spec row as
one change proposal. The run follows the procedure below and never merges,
edits the spec, or skips gates.

## Steps

1. Read the row from the tracked spec and its plan section. Read all contracts
   in `contracts/` that the row references. Verify that the row has a stable ID,
   an owner and a requirement description.
2. Search the existing code under `universal_skills/` and `tests/` for the
   behaviour the row describes before writing any new code. Verify that the
   search covers at least the skill folders and tests directory.
3. Implement the row with a test bound to its row ID using the pattern
   `mark.spec("<row-id>")` in the test source. Verify that the test exists in
   the same pull request as the implementation.
4. Commit the change with the `Spec: <row-id>` trailer directly above the
   `Co-Authored-By:` line. Verify that the commit message carries the trailer.
5. Run the gates the change touches by invoking `pre-commit run --all-files`.
   Verify that every hook passes and resolve failures before proceeding.
6. End with one report state: `progress`, `waiting`, `ready`, `blocked`,
   `failed` or `dropped`. Record the state and the row ID in the assignment
   record. Verify the state is one of the six allowed values.
7. Resolve a review thread when the thread's finding is fixed by calling
   `act` with the resolution tool and the thread id. Verify that the thread
   status reflects the fix.
8. Post one reply with a reason when a reviewer suggestion is declined.
   Call `act` with the reply tool and the suggestion id and the single-line
   reason. Verify the reply contains only the reason.
9. Stop work on an automated reviewer after a received `stop_addressing`
   verdict. Verify that no further replies or actions are sent.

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

<!-- spec:begin -->
## Goal

Spec Row Delivery

## Steps

1. Initialize skill-graph-builder
   - Run: `skill-graph-builder.setup`
   - Verify: All inputs available
2. Execute skill-graph-builder
   - Run: `skill-graph-builder.execute`
   - Verify: Output produced
3. Verify skill-graph-builder results
   - Run: `skill-graph-builder.verify`
   - Verify: Success criteria met
4. Complete step 1 of skill-workflow-builder
   - Run: `mcp_tool`
   - Verify: Step 1 completes successfully
5. Complete step 2 of skill-workflow-builder
   - Run: `mcp_tool`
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
| Step 4 fails | The check did not hold: Step 1 completes successfully | - DAG has cycle: fix dependencies and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - DAG has cycle: fix dependencies and retry. |
<!-- spec:end -->
