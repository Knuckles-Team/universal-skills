# US-VOLATILITY-FORECAST-PROJECT — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

File the shipped `volatility-forecast-project` skill: 3 leaf rows bound to the generic checks in `tests/test_volatility_forecast_project.py`, plus 1 rollup parents. No code changes; the skill ships at `universal_skills/skills/volatility-forecast-project/`.

## Technical Context

- **Language/Version**: Markdown skill text; Python tests under the repository floor 3.12
- **Primary Dependencies**: none new; pytest reads the skill file
- **Storage**: N/A
- **Testing**: pytest; `tests/test_volatility_forecast_project.py` binds every leaf row
- **Target Platform**: any agent harness that loads `SKILL.md` folders
- **Project Type**: content library
- **Performance Goals**: N/A
- **Constraints**: the skill is atomic and portable; the rows file shipped behaviour only
- **Scale/Scope**: one shipped skill, 4 rows

## Constitution Check

- R-I, a skill is atomic and portable: pass, `volatility-forecast-project` does one job and passes the frontmatter gates.
- R-II, paths are legal: pass, the new spec files stay within the path and name limits.
- R-III, the connector scaffold: not touched.

## Project Structure

```text
specs/volatility-forecast-project/spec.md                    existing: the workflow narrative
specs/volatility-forecast-project/requirements.md            new: the filed rows
specs/volatility-forecast-project/plan.md                    new: this plan
specs/volatility-forecast-project/tasks.md                    new: one task per leaf row
specs/volatility-forecast-project/test-spec.md               new: the test map and failure modes
specs/volatility-forecast-project/research.md                new: grounding, assumptions and review
specs/volatility-forecast-project/checklists/requirements.md new: the quality checklist
specs/README.md                         existing: the index entry
universal_skills/skills/volatility-forecast-project/SKILL.md existing: the shipped skill
tests/test_volatility_forecast_project.py                             existing: the bound tests
```

## Phase 0: Research

The grounding, assumptions and gap sweep are in [research.md](research.md).

## Phase 1: Design

The rows file the shipped skill as it stands. No code changes and no new skill.

### Design answers

- **Owner:** the family owns its rows; `tests/test_volatility_forecast_project.py` owns the bound checks.
- **Cohesion:** every row describes one shipped skill file.
- **Dependency direction:** the rows name the test; the test does not depend on the rows.
- **Interface depth:** none — an agent loads the skill by name; nothing sits between caller and skill.
- **Special cases:** a rollup parent files no behaviour of its own; its children carry the rows.
- **State:** none stored.
- **Environment:** the tests read files from the checkout; no environment variable matters.

## Phase 2: Task approach

One task per leaf row, in row order. The rollup parent needs no task line because its children carry the work.

## Complexity Tracking

none

## Build contract

`python -m pytest -q tests/test_volatility_forecast_project.py` proves every leaf row. `uvx pre-commit run --files specs/volatility-forecast-project` runs the repository hooks. No new gate and no duplicate implementation.

## Production caller chain

The entry point `pyproject.toml:151` exposes the package skills tree. The `install-universal` command (`pyproject.toml:145`) installs it. An agent loads `volatility-forecast-project` by name and reads `universal_skills/skills/volatility-forecast-project/SKILL.md`. No path is deleted.

## Cross-repo seams

none
