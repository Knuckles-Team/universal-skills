# US-SKILL-EVAL-AUTHOR — Quickstart

Load the skill in any agent harness that installs `SKILL.md` folders, then
run the authoring steps for a target skill:

1. Add one golden case with tool mocks (`skills.eval.case.add`).
2. Add the real prompts from traces with their expected trajectories.
3. Add the author-judged cases last.
4. Calibrate the judge against the annotated set (`skills.eval.calibrate`).
5. Run the suite and read the pass-rate band (`skills.eval.run`).

Scenario: a skill with no evals gets its first suite in one authoring pass,
the cases come out golden-first, trace-second, author-judged-last, and the
calibration answer shows the agreement score above the engine minimum.

Proof scenario and test command:

```sh
uv run --frozen --no-sync pytest tests/test_skill_eval_author.py -q
```

The hot-path journey (`US-SKILL-EVAL-AUTHOR-R007`, planned) drives the
authoring procedure over the committed skill folder and case entries; the
served-side suite run is proven by the owning repositories' tests.
