---
name: verify-claim
description: >-
  Machine-check a statement and record the proof receipt as evidence on its
  claim. An agent proposes a formal statement, the lean-mcp connector checks it,
  and the receipt is recorded in the knowledge engine. Use when a claim must be
  proven rather than argued, when a theorem needs a checker verdict, or when a
  claim's standing depends on a machine-checked proof.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '951ef0ef4ec34ffafbb7fc841b28fa4dbb94b26ccfb3f7e099da92d842951f7f'
  domain: research
  skill_type: skill
  tags: [verification, lean, proof, claims, evidence, arbora]
---

# Verify a claim

A claim is proven only when a checker accepted a formal statement of it. This skill runs that loop through the arbora door. The agent never edits a receipt and never decides standing: the engine does.

<!-- spec:begin -->
## Goal

Machine-check a statement and record the proof receipt as evidence on its claim.

## Steps

1. Propose the claim. Call `write` with the engine claim operation `Propose` and the claim id, previewing first and resubmitting with the `plan_ref` and `execute=true`.
   - Run: `write`
   - Verify: The response returns the claim id in the engine's claim record.
2. Write the formal statement as a small, named Lean declaration in a project under the connector's workspace root, for example in `Claim.lean`.
   - Run: `Claim.lean`
   - Verify: `grep -n "theorem\|lemma" Claim.lean` shows the named declaration and no `sorry`.
3. Check it with `act` calling `fleet.call`, server `lean-mcp`, tool `lean_check`, arguments `project_dir`, `file` and `declaration`.
   - Run: `act`
   - Verify: The result carries a receipt with `checker_id`, `toolchain_version`, `declaration`, `artifact_digest`, `axioms`, `has_sorry` and `verdict`. A refusal such as `TOOLCHAIN_MISMATCH` or `CHECK_TIMEOUT` returns no receipt, so report the code and stop.
4. Record the receipt unchanged with `write` and the engine claim operation `RecordEvidence`, channel `process`, `supports` true, receipt in the `proof` field, preview first.
   - Run: `write`
   - Verify: The returned evidence entry holds the same `artifact_digest` as the receipt.
5. Link the declaration with `write` of the `formalizes` edge from the declaration to the claim.
   - Run: `write`
   - Verify: `ask` on the claim shows the `formalizes` edge.
6. Read the standing with `ask` and the engine claim operation `Get`.
   - Run: `ask`
   - Verify: The reported standing is `proven` or `unproven` and that the axioms are listed.

## Outputs

- The reported standing is `proven` or `unproven` and that the axioms are listed.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The response returns the claim id in the engine's claim record | Call `find` with `intent="claim propose"` to read the exact operation id and use it. |
| Step 2 fails | The check did not hold: `grep -n "theorem\|lemma" Claim.lean` shows the named declaration and no `sorry` | Align the `lean-toolchain` file in the project with the connector's toolchain version, then call `lean_check` again with the same arguments. |
| Step 3 fails | The check did not hold: The result carries a receipt with `checker_id`, `toolchain_version`, `declaration`, `artifact_digest`, `axioms`, `has_sorry` and `verdict`. A refusal such as `TOOLCHAIN_MISMATCH` or `CHECK_TIMEOUT` returns no receipt, so report the code and stop | Split the statement into smaller lemmas in `Claim.lean` and check the named final declaration. |
| Step 4 fails | The check did not hold: The returned evidence entry holds the same `artifact_digest` as the receipt | Call `find` with `intent="claim propose"` to read the exact operation id and use it. |
| Step 5 fails | The check did not hold: `ask` on the claim shows the `formalizes` edge | Stop, read the output of `write`, fix the input it names and run the step again. |
| Step 6 fails | The check did not hold: The reported standing is `proven` or `unproven` and that the axioms are listed | Call `find` with `intent="claim propose"` to read the exact operation id and use it. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `TOOLCHAIN_MISSING` refusal | The project's `lean-toolchain` names a Lean version the connector host has not installed | Report the install command from the refusal detail to the operator; the project's own pin decides the version, so do not edit it to match the host. Call `lean_check` again once the toolchain is installed. |
| `TOOLCHAIN_MISMATCH` refusal | The connector host is limited to one Lean version and the project pins another | Report the refusal; either the operator lifts the limit or the project is aligned with the host's version. Then call `lean_check` again with the same arguments. |
| `CHECK_TIMEOUT` refusal | The declaration is too heavy for the checker budget | Split the statement into smaller lemmas in `Claim.lean` and check the named final declaration. |
| `has_sorry` is true | A proof step was left as `sorry` | Record the receipt as is, report the claim as unproven, and replace every `sorry` before re-checking. |
| Operation id not found | The engine claim operation name differs in this deployment | Call `find` with `intent="claim propose"` to read the exact operation id and use it. |

## Rules

- A receipt with `has_sorry` true or verdict `fail` is recorded as it is and never reported as proven.
- Report an axiom outside `propext`, `Classical.choice` and `Quot.sound` as nonstandard.
- Discover the exact operation ids with `find` before concluding that one is missing.
- A statement the agent cannot formalize stays a claim. Say so; do not weaken the statement to make it check.
