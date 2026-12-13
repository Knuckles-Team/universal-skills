# US-SKILL-EVAL-AUTHOR — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

Give the eval-authoring skill its full spec family: define the existing
rows (case mix, ordering, calibration floor, recovery), add the adversarial
and fault case authoring (R005), the step-level grading contract (R006) and
the hot-path authoring journey (R007). The skill composes the suite; the
engine runs and scores it. No skill content changes with the spec rows
except the committed case entries the new rows name.

## Technical Context

- **Language/Version**: Python 3.12 floor; the skill is content (Markdown,
  YAML, JSONL) with pytest checks
- **Primary Dependencies**: none at runtime; the served operations
  `skills.eval.case.add`, `skills.eval.calibrate` and `skills.eval.run` are
  the engine's, reached by the agent that loads the skill
- **Storage**: `evals/prompts.jsonl` holds the committed case entries
- **Testing**: pytest, `tests/test_skill_eval_author.py`
- **Target Platform**: any agent harness that loads `SKILL.md` folders
- **Project Type**: content skill
- **Performance Goals**: the authoring journey runs inside the repository
  pytest budget; the suite size stays bounded by the committed case entries
- **Constraints**: atomic skill, portable frontmatter, no third-party
  product named in a row, no suite state in the skill
- **Scale/Scope**: one skill folder, one test module, one committed case
  file; the engine holds every suite state

## Constitution Check

- R-I, a skill is atomic and portable: pass, one purpose (author an eval
  suite for a skill), portable frontmatter, no private data.
- R-II, paths are legal: pass, every new path is short kebab-case under the
  skill folder, `specs/skill-eval-author/` and `tests/`.
- R-III, the connector scaffold: not touched.

## Project Structure

```text
specs/skill-eval-author/requirements.md     new: the row table
specs/skill-eval-author/test-spec.md        new: the test contract
specs/skill-eval-author/tasks.md             new: the task lines
specs/skill-eval-author/plan.md              new: this plan
specs/skill-eval-author/research.md          new: the research record
specs/skill-eval-author/quickstart.md        new: how to run the proof
specs/skill-eval-author/contracts/           new: the seam contract
specs/skill-eval-author/checklists/          new: the quality checklist
universal_skills/skills/skill-eval-author/   existing: the skill folder
tests/test_skill_eval_author.py             existing: the bound tests
```

## Phase 0: Research

No unknowns remain: the three public eval guides are cited in
`research.md`, the served operations and the engine family are grounded in
the owning repositories, and every assumption below is decided.

## Phase 1: Design

- **Owner.** This repository owns the authoring guidance and the committed
  case entries; the engine owns the suite run and the facts.
- **Cohesion.** One skill, one purpose: author an eval suite.
- **Dependency direction.** The skill names the served operations; the
  operations never name the skill.
- **Interface depth.** The case format (`expected_trajectory`, `forbidden`,
  markers, fault scripts) is the interface; the skill text stays prose.
- **Special cases.** Adversarial and fault cases extend the same case
  format; no second schema exists.
- **State.** None in the skill; the engine stores the suite.
- **Environment.** No environment variable and no credential.

## Phase 2: Task approach

Tasks T001 to T011 in `tasks.md`, one per row: the defined rows bind their
existing tests, the new rows bind planned tests in
`tests/test_skill_eval_author.py`. The case entries land in
`evals/prompts.jsonl` with the fields R005 and R006 name.

## Complexity Tracking

No complexity violation: the family adds rows and tests to an existing
atomic skill and holds no new code path.

## Build contract

`uv run --frozen --no-sync pytest tests/test_skill_eval_author.py -q` and
`uvx pre-commit run --all-files` through the validation wave wrapper.

## Production caller chain

The entry point `scion_sdk.connector` exposes the skills tree; an agent
loads `skill-eval-author` by name and runs the compiled steps, which call
the served eval operations as the verified caller. The engine runs and
scores the suite; the skill holds no state.

## Cross-repo seams

- `US-SKILL-EVAL-AUTHOR-R001`: the skill composes the suite through the served eval operations, the engine skill-eval family that runs and scores it, and the clean-room harness; see `contracts/skill-eval-ops.md`.
