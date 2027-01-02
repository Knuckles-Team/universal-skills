# US-FREQTRADE-STRATEGY-DEPLOY — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

Freqtrade strategy scaffold, optimize, dry-run, live. The capability is the text of one workflow skill, `execution_mode: parallel` in `universal_skills/skills/freqtrade-strategy-deploy/`. An agent loads it by name. Bound tests in `tests/test_freqtrade_strategy_deploy.py` read the skill text. No code path changes with this plan.

## Technical Context

- **Language/Version**: Markdown skill text; Python 3.14 tests (floor 3.12)
- **Primary Dependencies**: `data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools)`
- **Storage**: none in this repository
- **Testing**: pytest, `tests/test_freqtrade_strategy_deploy.py`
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
universal_skills/skills/freqtrade-strategy-deploy/SKILL.md         existing: the skill text
universal_skills/skills/freqtrade-strategy-deploy/evals/           existing
universal_skills/skills/freqtrade-strategy-deploy/references/      existing
universal_skills/skills/freqtrade-strategy-deploy/skill.spec.yml   existing
tests/test_freqtrade_strategy_deploy.py                            existing: bound tests
tests/_workflow_skill.py                                           existing: shared skill reader
```

## Phase 0: Research

no unknowns

## Phase 1: Design

The skill declares these steps. Each line names the step heading and its place in the skill.

- `universal_skills/skills/freqtrade-strategy-deploy/SKILL.md:82` — `Step 1: Strategy Coder`
- `universal_skills/skills/freqtrade-strategy-deploy/SKILL.md:89` — `Step 2: Hyperparameter Tuner [depends_on: strategy-coder]`
- `universal_skills/skills/freqtrade-strategy-deploy/SKILL.md:96` — `Step 3: Dry Run Verify [depends_on: hyperparameter-tuner]`
- `universal_skills/skills/freqtrade-strategy-deploy/SKILL.md:103` — `Step 4: Live Enable Trigger [depends_on: dry-run-verify]`
- `universal_skills/skills/freqtrade-strategy-deploy/SKILL.md:110` — `Step 5: KG Persistence [depends_on: live-enable-trigger]`

Each named failure has one row in the failure recovery table at `universal_skills/skills/freqtrade-strategy-deploy/SKILL.md:117`.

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

`python -m pytest -q tests/test_freqtrade_strategy_deploy.py` and `uvx pre-commit run --files <changed files>`.

## Production caller chain

The entry point `scion_sdk.connector` (`pyproject.toml:150`) exposes the skills tree. The `universal-installer` skill installs it, and an agent loads `freqtrade-strategy-deploy` by name. No path is deleted.

## Cross-repo seams

none: no row of this spec cites a row of another repository.
