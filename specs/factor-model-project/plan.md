# US-FACTOR-MODEL-PROJECT — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

Fama-French 3-factor portfolio project. The capability is the text of one workflow skill in `universal_skills/skills/factor-model-project/`. An agent loads it by name. Bound tests in `tests/test_factor_model_project.py` read the skill text. No code path changes with this plan.

## Technical Context

- **Language/Version**: Markdown skill text; Python 3.14 tests (floor 3.12)
- **Primary Dependencies**: `data-science-mcp, statsmodels, yfinance, GitHub, graph_write`
- **Storage**: none in this repository
- **Testing**: pytest, `tests/test_factor_model_project.py`
- **Target Platform**: any agent harness that loads `SKILL.md` folders
- **Project Type**: content library
- **Performance Goals**: N/A
- **Constraints**: one job per skill, portable frontmatter, no private data
- **Scale/Scope**: one skill, 12 rows

## Constitution Check

- R-I, a skill is atomic and portable: pass, one skill folder with its own frontmatter and trigger.
- R-II, paths are legal: pass, the paths below are short kebab-case names.
- R-III, the connector scaffold: not touched.

## Project Structure

```text
universal_skills/skills/factor-model-project/SKILL.md         existing: the skill text
universal_skills/skills/factor-model-project/evals/           existing
universal_skills/skills/factor-model-project/references/      existing
universal_skills/skills/factor-model-project/skill.spec.yml   existing
tests/test_factor_model_project.py                            existing: bound tests
tests/_workflow_skill.py                                      existing: shared skill reader
```

## Phase 0: Research

no unknowns

## Phase 1: Design

The skill declares these steps. Each line names the step heading and its place in the skill.

- `universal_skills/skills/factor-model-project/SKILL.md:75` — `Step 1: fetch-french-factors`
- `universal_skills/skills/factor-model-project/SKILL.md:83` — `Step 2: fetch-returns`
- `universal_skills/skills/factor-model-project/SKILL.md:91` — `Step 3: regress-factors [depends_on: Step 1, Step 2]`
- `universal_skills/skills/factor-model-project/SKILL.md:98` — `Step 4: interpret-loadings [depends_on: Step 3]`
- `universal_skills/skills/factor-model-project/SKILL.md:105` — `Step 5: github-publish [depends_on: Step 4]`
- `universal_skills/skills/factor-model-project/SKILL.md:112` — `Step 6: kg-persist [depends_on: Step 5]`

Each named failure has one row in the failure recovery table at `universal_skills/skills/factor-model-project/SKILL.md:118`.

### Design answers

- **Owner:** universal-skills owns the skill text; each named tool or specialist keeps its own behaviour.
- **Cohesion:** the steps, their checks and their failure recovery change together in `SKILL.md`.
- **Dependency direction:** the skill names what it calls; nothing it calls depends on this skill.
- **Interface depth:** none: the change adds no abstraction; the skill name is the whole interface.
- **Special cases:** none beyond the failures the skill text names.
- **State:** none stored by the skill; a run keeps its results in the tools it calls.
- **Environment:** endpoints and credentials come from the configuration of the called tools, not from the skill.

## Phase 2: Task approach

One task per row in `tasks.md`. Child rows come before the row that rolls them up.

## Complexity Tracking

none

## Build contract

`python -m pytest -q tests/test_factor_model_project.py` and `uvx pre-commit run --files <changed files>`.

## Production caller chain

The entry point `scion_sdk.connector` (`pyproject.toml:150`) exposes the skills tree. The `universal-installer` skill installs it, and an agent loads `factor-model-project` by name. No path is deleted.

## Cross-repo seams

none: no row of this spec cites a row of another repository.
