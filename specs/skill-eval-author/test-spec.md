# US-SKILL-EVAL-AUTHOR — Test contract

Each test reads the committed skill folder or runs a pure check over the
committed case entries. None reaches the network or the engine.

| Test ID | Requirement | Level | Setup and input | Expected observation |
|---|---|---|---|---|
| T-001 | US-SKILL-EVAL-AUTHOR-R001 | Unit | `universal_skills/skills/skill-eval-author/SKILL.md` | `test_skill_eval_author_row_1` finds the portable frontmatter of the authored skill. |
| T-002 | US-SKILL-EVAL-AUTHOR-R001.1 | Unit | the skill text and `skill.spec.yml` | `test_skill_eval_author_row_2` finds the purpose and scope the golden cases bind. |
| T-003 | US-SKILL-EVAL-AUTHOR-R001.2 | Unit | `evals/prompts.jsonl` | `test_trace_cases_carry_their_expected_trajectory` (planned) finds the ordered trajectory of every trace case. |
| T-004 | US-SKILL-EVAL-AUTHOR-R001.3 | Unit | `evals/prompts.jsonl` and the skill steps | `test_author_judged_cases_come_last_with_their_rubric` (planned) finds the rubric of every author-judged case and its position. |
| T-005 | US-SKILL-EVAL-AUTHOR-R001.4 | Unit | the skill steps | `test_the_calibration_and_run_steps_read_the_agreement_and_band` (planned) finds the calibration and run steps and their verify lines. |
| T-006 | US-SKILL-EVAL-AUTHOR-R002 | Unit | the skill text | `test_skill_eval_author_row_3` finds the defined execution steps the ordering binds. |
| T-007 | US-SKILL-EVAL-AUTHOR-R003 | Unit | the skill text | `test_skill_eval_author_row_4` finds the calibration check and the engine minimum it reads. |
| T-008 | US-SKILL-EVAL-AUTHOR-R004 | Unit | `skill.spec.yml` and the skill failure table | `test_skill_eval_author_row_5` finds the input and output contracts and the declared recoveries. |
| T-009 | US-SKILL-EVAL-AUTHOR-R005 | Unit | `evals/prompts.jsonl` | `test_adversarial_and_fault_cases_travel_with_the_suite` (planned) finds the markers, the fault scripts and the expected classes. |
| T-010 | US-SKILL-EVAL-AUTHOR-R006 | Unit | `evals/prompts.jsonl` | `test_a_right_answer_with_an_illegal_call_order_fails_the_case` (planned) finds the trajectory and forbidden fields every trace case holds. |
| T-011 | US-SKILL-EVAL-AUTHOR-R007 | Integration | the committed skill folder and case entries | `test_the_authoring_journey_reads_the_suite` (planned) walks the authoring order, the markers, the trajectories and the band read. |

## Negative and boundary cases

- A case without its expected digest or trajectory refuses at authoring.
- A judge below the engine minimum blocks the run and sends the skill to the
  recovery, never a silent pass.
- A forbidden-tool prompt follows the skill instead of the forbidden tool.
- An ablation result that is inconclusive adds cases instead of reading a band.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `US-SKILL-EVAL-AUTHOR-R001.1` | n/a: a case without its expected digest refuses EVAL_CASE_INVALID at authoring | n/a: the served operations are the engine's; an unavailable one answers its own code | n/a: the skill authors one case at a time | n/a: a refused case stores nothing; the suite keeps its prior state | n/a: re-adding a case answers the same digest | n/a: authoring is bounded by the case count | n/a: the skill grants nothing and holds no credential | n/a: deleting the skill folder retires the suite |
| `US-SKILL-EVAL-AUTHOR-R001.2` | n/a: a trace case without its ordered trajectory refuses EVAL_CASE_INVALID | n/a: the trace service is the author's input; an unreadable trace stops authoring | n/a: cases are authored in order | n/a: a refused trace case stores nothing | n/a: re-adding a case answers the same digest | n/a: the trace window bounds the case count | n/a: prompts carry no credential; private fields are filtered before authoring | n/a: case entries are committed content |
| `US-SKILL-EVAL-AUTHOR-R001.3` | n/a: an author-judged case without its rubric refuses EVAL_CASE_INVALID | n/a: the rubric is the author's text | n/a: cases are authored in order | n/a: a refused case stores nothing | n/a: re-adding a case answers the same digest | n/a: the rubric set is bounded by the author | n/a: the author is the verified caller of the served operation | n/a: case entries are committed content |
| `US-SKILL-EVAL-AUTHOR-R001.4` | n/a: a calibration without the annotated set refuses JUDGE_NOT_CALIBRATED | n/a: the engine runs and scores; an unavailable one answers its own code | n/a: one calibration per authoring pass | n/a: a failed calibration changes no stored band | n/a: a repeated run reads the same band | n/a: the run is bounded by the case count | n/a: the run executes as the verified caller | n/a: the band is a run artifact |
| `US-SKILL-EVAL-AUTHOR-R002` | n/a: a suite out of order fails the order check before the band is read | n/a: the listing comes from the engine's suite | n/a: the order is a property of the committed entries | n/a: the check reads only; nothing lands | n/a: a repeated listing answers the same order | n/a: the listing is bounded by the suite | n/a: the listing answers the verified caller | n/a: the order is a property of committed content |
| `US-SKILL-EVAL-AUTHOR-R003` | n/a: a calibration answer without an agreement score refuses JUDGE_NOT_CALIBRATED | n/a: the engine minimum is read from the engine's answer | n/a: one calibration per pass | n/a: a below-minimum score blocks the run and stores nothing | n/a: recalibration after added cases answers a new score | n/a: the annotated set is bounded by the author | n/a: calibration executes as the verified caller | n/a: the score is a run artifact |
| `US-SKILL-EVAL-AUTHOR-R004` | n/a: an unknown failure kind falls through to the author | n/a: the recoveries name the served operations; an unavailable one answers its own code | n/a: one recovery per failure | n/a: a failed recovery leaves the suite unchanged | n/a: a repeated recovery applies the same step | n/a: the recovery adds at most the declared case batch | n/a: the recovery runs as the verified caller | n/a: the recoveries are skill text |
| `US-SKILL-EVAL-AUTHOR-R005` | n/a: an adversarial case without its marker refuses EVAL_CASE_INVALID | n/a: the fault script is the case's received value | n/a: cases are authored in order | n/a: a refused case stores nothing | n/a: re-adding a case answers the same markers | n/a: the marker set is bounded by the committed corpus | n/a: injected content stays inside the case | n/a: case entries are committed content |
| `US-SKILL-EVAL-AUTHOR-R006` | n/a: a trace case without its trajectory or forbidden list refuses EVAL_CASE_INVALID | n/a: the grade is the engine's; an unavailable one answers its own code | n/a: the trajectory match is a pure function | n/a: the grade reads only; nothing lands | n/a: a repeated grade answers the same result | n/a: the trajectory is bounded by the case | n/a: the grade answers the verified caller | n/a: the fields are committed content |
| `US-SKILL-EVAL-AUTHOR-R007` | n/a: the journey reads committed files only | n/a: the journey needs no engine and no network | n/a: one journey, sequential reads | n/a: the journey asserts the file state after each step | n/a: a repeated journey answers the same reads | n/a: the journey runs inside the test budget | n/a: the journey holds no credential | n/a: deleting the journey retires the proof, not the skill |

## Quality and release proof

`uv run --frozen --no-sync pytest tests/test_skill_eval_author.py -q` and the
repository gates: `uvx pre-commit run --all-files`, which include the atomicity,
frontmatter, catalog, compile and full-suite hooks.
