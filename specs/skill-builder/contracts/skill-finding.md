# Seam: an approved skill finding becomes one change

Governing spec: [spec.md](../spec.md).
Provider: medulla MEDULLA-DECISION-ENGINE-R817.6
Provider: medulla MEDULLA-DECISION-ENGINE-R817.8
Consumer: universal-skills US-SKILL-BUILDER-R004

## Wire shape

The builder reads one approved proposal: its id, the skill, the skill revision, the action (`refine`, `split`, `merge` or `retire`) and the evidence ids. It answers through the engine `DecisionLog` review with the merged commit, the baseline receipt, the candidate receipt and the gate verdicts, or with a reason.

## Refusal codes

`EVOLUTION_EVIDENCE_MISSING` names the missing fact. `EVOLUTION_NO_GAIN` refuses a change whose gain on the held-out prompts is not above zero.

## Authoritative types

The proposal types of medulla in `crates/medulla-decision-outcome-types/src/decision/evolution.rs`.

## Test vectors

`tests/test_skill_builder.py::test_a_finding_is_closed_by_a_merged_commit_or_a_reason`.
