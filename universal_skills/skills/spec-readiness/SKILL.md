---
name: spec-readiness
domain: development
skill_type: skill
description: "Author a thick spec by the fixed readiness formula (grounding, row shape, failure-mode matrix, lifecycles, assumption ledger, gap and contradiction sweeps, alternatives). Use when a feature needs a spec with no assumptions, gaps or contradictions, before writing rows."
license: MIT
tags: [spec, readiness, intake]
metadata:
  version: '1.0.0'
---

# spec-readiness

Run the steps in order. Do not write a row before step 1 is done. Use this skill when a feature needs a spec with no assumptions, gaps or contradictions. The standard is `reference/spec-standard.md` section "Spec readiness" in the pipelines repository; `pipelines-hook spec-standard` checks the result (`READY-*` hook IDs). The skeleton is `templates/spec/research.md` there.

## Intake

Ask the owner for the outcome, the actors and the repository that owns it (route with `ecosystem-boundaries.md`). Search `git grep -n "<term>" -- specs` first and extend an owning spec before creating one.

## Steps

1. Ground the change: list every caller, entry point, data store, contract, existing row and cross-repository row under `## Grounding` in `research.md`, each with a `file:line` or row ID, and confirm each citation with `git grep -n "<term>"` and `pipelines-hook spec-id-index`.
2. Shape each row: give it `Trigger: When|While|If ...`, a one-sentence `Outcome:`, `Refuses: CODE_A.` or `Refuses: none.`, `Depends:` and a bound test, and check it with `pipelines-hook spec-standard`.
3. Fill the failure-mode matrix: add `## Failure modes` to `test-spec.md` with one line per row and the nine columns Row, Invalid input, Missing dependency, Concurrency or race, Partial failure, Retry and idempotency, Timeout or limit, Authz boundary, Upgrade, migration, rollback, each cell a covering row ID or `n/a: <reason>`, and confirm no `READY-FM-` line remains.
4. Name each lifecycle: give the row `Lifecycle: <name>` and add `## State machine: <name>` to `data-model.md` with a `From | Event | To` table, `Initial:`, `Terminal:`, `Refusal:` and `Illegal pairs:`, and confirm no `READY-LIFECYCLE` line remains.
5. Keep the assumption ledger: write each `A-n` with `Status: open | resolved-by-fact <citation> | decided D-n` and `Decision:` under `## Assumptions`, and confirm no `open` entry remains.
6. Sweep the gaps: answer crud, consumers, config, docs, observability, security-privacy, performance, deploy and non-goals under `## Gap sweep` with a row ID or `n/a: <reason>`, and confirm no `READY-GAP-` line remains.
7. Sweep the contradictions: write the same-repo, cross-repo-index, constitution and ecosystem-boundaries lines under `## Contradictions` and resolve each `C-n` with `Resolution:`, and confirm no `READY-CONTRA-` line remains.
8. Record the alternatives: write each as a bullet with `Rejected: <reason>` under `## Alternatives`, and confirm `pipelines-hook spec-standard` prints no `READY-ALT` line.
9. Hand the spec to a different agent with the `spec-red-team` skill, and confirm `## Review` names a `Reviewer:` other than the author.

A spec is READY when `PIPELINES_READINESS_BLOCKING=1 pipelines-hook spec-standard` prints no `READY-*` line for it. If a step fails, read the hook ID in the line and repeat that step.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| `READY-SECTION` line | A research section is missing or empty | Fill the named section from `templates/spec/research.md` in the pipelines repository |
| `READY-FM-CELL` line | A matrix cell is empty | Write a covering row ID or `n/a: <reason>` in that cell |
| `READY-REVIEW-OPEN` line | A finding has no closure | Add `Closed by: <row ID>` or `decided D-n` to the `R-n` line |
