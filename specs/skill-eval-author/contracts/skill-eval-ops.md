# Contract — skill-eval-ops

Provider: arbora ARBORA-OPS-R955
Provider: medulla MEDULLA-DECISION-ENGINE-R711.3
Provider: meristem MERISTEM-HARNESS-CYCLE-R098
Consumer: universal-skills US-SKILL-EVAL-AUTHOR-R001

## Wire shape

The skill composes the suite and never calls the engine directly: the agent
that loads the skill runs the compiled steps, which invoke the served
operations `skills.eval.case.add`, `skills.eval.calibrate` and
`skills.eval.run` as the verified caller (`ARBORA-OPS-R955`). The engine
skill-eval family (`MEDULLA-DECISION-ENGINE-R711.3`) runs and scores the
suite over the clean-room results the harness produces
(`MERISTEM-HARNESS-CYCLE-R098`). This repository ships the authoring prose
and the committed case entries only; it holds no suite state and no engine
client.

## Refusal codes

The engine refuses with `EVAL_CASE_INVALID` and `JUDGE_NOT_CALIBRATED` and
the suite-run codes of the owning rows; the skill text names the codes and
their recovery, never re-maps them. The served operations add their own
scope refusals. This repository refuses nothing at runtime: the skill is
content.

## Authoritative types

The case entries (`evals/prompts.jsonl`) are this repository's committed
content: prompt, expected trajectory, forbidden tools, markers, fault script
and expected class. The suite, the band and the agreement score are engine
types; the skill reads them from the served answers.

## Test vectors

- `ARBORA-OPS-R955` <-> `US-SKILL-EVAL-AUTHOR-R001`: the served operations
  the skill names are the ones arbora serves; the seam is proven by the
  arbora family's own bound test for `skills.eval.case.add`.
- `MERISTEM-HARNESS-CYCLE-R098` <-> `US-SKILL-EVAL-AUTHOR-R001.2`: the
  trace cases hold the trajectories the harness's clean-room runs record;
  the format is checked by `tests/test_skill_eval_author.py::test_trace_cases_carry_their_expected_trajectory`
  (planned).
