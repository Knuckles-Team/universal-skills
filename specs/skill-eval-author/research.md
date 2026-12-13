# US-SKILL-EVAL-AUTHOR — Research

## Eval authoring (R005 to R007)

The owner direction of 2026-12-13 extends this family with the eval rows the
skill was missing: adversarial and fault case authoring (R005), the
step-level grading contract every trace case must carry (R006) and the
hot-path authoring journey (R007). The three public guides below drove the
design (cases from production traces, checks on final response AND
intermediate actions, judges validated against annotated sets, datasets and
suites pinned by digest).

Sources:
- https://developers.openai.com/api/docs/guides/evaluation-best-practices
- https://developers.openai.com/api/docs/guides/agent-evals
- https://developers.openai.com/blog/eval-skills

## Grounding

- Entry point: `universal_skills/skills/skill-eval-author/SKILL.md:27` (the
  authoring steps) and `universal_skills/skills/skill-eval-author/skill.spec.yml:1` (the
  compiled steps and recoveries).
- Existing content: the five authoring steps of `SKILL.md:29` (golden case,
  trace case, author-judged case, calibration, run), the `on_failure`
  recoveries of `skill.spec.yml:13`, the `expected_trajectory` and
  `forbidden` fields `evals/prompts.jsonl:1` already holds.
- Existing rows: US-SKILL-EVAL-AUTHOR-R001 (the case-mix rollup),
  US-SKILL-EVAL-AUTHOR-R001.1 to US-SKILL-EVAL-AUTHOR-R001.4 (the four
  authoring steps), US-SKILL-EVAL-AUTHOR-R002 (ordering),
  US-SKILL-EVAL-AUTHOR-R003 (the calibration floor),
  US-SKILL-EVAL-AUTHOR-R004 (recovery).
- Cross-repo seams (bound by `contracts/skill-eval-ops.md`): ARBORA-OPS-R955 (the served eval operations, arbora), MEDULLA-DECISION-ENGINE-R711.3 (the engine skill-eval family, medulla), MERISTEM-HARNESS-CYCLE-R098 (the clean-room harness, meristem).

## Assumptions

- A-1: The engine minimum agreement score is read from the calibration answer, never written into the skill. Status: decided D-1. Decision: the skill text names the check; the number is the engine's answer.
- A-2: The adversarial markers and fault scripts are committed case entries; the skill holds no injection corpus of its own. Status: decided D-2. Decision: the markers and scripts travel inside `evals/prompts.jsonl` with the cases.
- A-3: Private fields of a trace are filtered before a prompt becomes a case. Status: decided D-3. Decision: the author filters private fields at authoring time; the engine stores the filtered case.

## Decisions

- D-1: The calibration floor is read from the engine's answer at authoring time; no threshold lives in the skill.
- D-2: Adversarial markers, fault scripts and expected classes are committed case entries; there is no second injection corpus.
- D-3: Private fields are filtered at authoring time; the engine stores filtered cases only.

## Gap sweep

- crud: US-SKILL-EVAL-AUTHOR-R005, US-SKILL-EVAL-AUTHOR-R006 (the case entries are committed content; the skill stores no suite state)
- consumers: US-SKILL-EVAL-AUTHOR-R001 (the agent that loads the skill; the engine skill-eval family scores the suite)
- config: n/a: no knob; the engine minimum is read from the calibration answer (US-SKILL-EVAL-AUTHOR-R003)
- docs: US-SKILL-EVAL-AUTHOR-R001 (the seam contract `contracts/skill-eval-ops.md`; the owning contracts live in the other repositories)
- observability: US-SKILL-EVAL-AUTHOR-R001.4 (the calibration and run answers carry the agreement score and the band)
- security-privacy: US-SKILL-EVAL-AUTHOR-R001.2 (prompts carry no credential; private fields are filtered before authoring)
- performance: n/a: authoring is bounded by the case count (US-SKILL-EVAL-AUTHOR-R007)
- deploy: n/a: content skill shipped through the existing entry point (US-SKILL-EVAL-AUTHOR-R001)
- non-goals: n/a: the skill runs no suite, stores no facts and calibrates no judge itself (US-SKILL-EVAL-AUTHOR-R001)

## Contradictions

- same-repo: none found for R005 to R007; the rows extend the committed case format instead of a second case schema.
- cross-repo-index: none found; the operations and the engine family keep their own ownership.
- constitution: none found; the skill stays atomic and portable.
- ecosystem-boundaries: none found; authoring guidance is this repository's, the suite run is the engine's.

## Alternatives

- Authoring adversarial cases by hand per skill. Rejected: the markers and fault scripts travel as committed case entries so every consumer grades the same grammar.
- Grading only the final answer. Rejected: the guide's intermediate-action check and the committed `expected_trajectory` fields already grade the call order; R006 makes the contract explicit.

## Review

- Author: the eval-specs lane agent
- Reviewer: the lane reviewer agent, independent of the author, before the branch lands
