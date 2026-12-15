# US-FREQTRADE-STRATEGY-DEPLOY — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

The family files the `Freqtrade strategy scaffold, optimize, dry-run, live` workflow: 12 rows in requirements.md, 10 leaf rows with task lines in tasks.md and the test map in test-spec.md. No code changes; the workflow ships at `universal_skills/skills/freqtrade-strategy-deploy/`.

## Technical Context

- **Language/Version**: Markdown skill text; Python tests under the repository floor 3.12
- **Primary Dependencies**: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
- **Storage**: N/A
- **Testing**: pytest; `tests/test_freqtrade_strategy_deploy.py` binds the rows it proves
- **Target Platform**: any agent harness that loads `SKILL.md` folders
- **Project Type**: content library
- **Performance Goals**: N/A
- **Constraints**: the skill is atomic and portable; the rows file shipped behaviour only
- **Scale/Scope**: one shipped workflow, 12 rows

## Constitution Check

- R-I, a skill is atomic and portable: pass, `freqtrade` does one job and passes the frontmatter gates.
- R-II, paths are legal: pass, the spec files stay within the path and name limits.
- R-III, the connector scaffold: not touched.

## Project Structure

```text
specs/freqtrade-strategy-deploy/spec.md                    existing: the workflow narrative
specs/freqtrade-strategy-deploy/requirements.md            existing: the filed rows
specs/freqtrade-strategy-deploy/plan.md                    new: this plan
specs/freqtrade-strategy-deploy/tasks.md                    new: one task per leaf row
specs/freqtrade-strategy-deploy/test-spec.md               existing: the test map
specs/freqtrade-strategy-deploy/checklists/requirements.md new: the quality checklist
specs/README.md                         existing: the index entry
universal_skills/skills/freqtrade-strategy-deploy/ existing: the shipped workflow
tests/test_freqtrade_strategy_deploy.py                             existing: the bound tests
```

## Phase 0: Research

No unknowns. The rows in [requirements.md](requirements.md) and the test map in [test-spec.md](test-spec.md) carry the grounding; the workflow narrative is [spec.md](spec.md).

## Phase 1: Design

The rows file the shipped workflow as it stands. No code changes and no new skill.

### Design answers

- **Owner:** the family owns its rows; `tests/test_freqtrade_strategy_deploy.py` owns the bound checks.
- **Cohesion:** every row describes one shipped workflow file.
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

`python -m pytest -q tests/test_freqtrade_strategy_deploy.py` proves the bound rows. `uvx pre-commit run --files specs/freqtrade-strategy-deploy` runs the repository hooks. No new gate and no duplicate implementation.

## Production caller chain

An agent loads the workflow skill from `universal_skills/skills/freqtrade-strategy-deploy/` and reads its `SKILL.md`. The tests in `tests/test_freqtrade_strategy_deploy.py` prove the rows. No path is deleted.

## Cross-repo seams

none
