# US-BENCHMARK-TRACKING-ERROR — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

Benchmark tracking error and drift alerts workflow. The capability is the text of one workflow skill, `execution_mode: parallel` in `universal_skills/skills/benchmark-tracking-error/`. An agent loads it by name. Bound tests in `tests/test_benchmark_tracking_error.py` read the skill text. No code path changes with this plan.

## Technical Context

- **Language/Version**: Markdown skill text; Python 3.14 tests (floor 3.12)
- **Primary Dependencies**: `data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools)`
- **Storage**: none in this repository
- **Testing**: pytest, `tests/test_benchmark_tracking_error.py`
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
universal_skills/skills/benchmark-tracking-error/SKILL.md         existing: the skill text
universal_skills/skills/benchmark-tracking-error/evals/           existing
universal_skills/skills/benchmark-tracking-error/references/      existing
universal_skills/skills/benchmark-tracking-error/skill.spec.yml   existing
tests/test_benchmark_tracking_error.py                            existing: bound tests
tests/_workflow_skill.py                                          existing: shared skill reader
```

## Phase 0: Research

no unknowns

## Phase 1: Design

The skill declares these steps. Each line names the step heading and its place in the skill.

- `universal_skills/skills/benchmark-tracking-error/SKILL.md:82` — `Step 1: Benchmark Returns Collector`
- `universal_skills/skills/benchmark-tracking-error/SKILL.md:89` — `Step 2: Tracking Error Calculator [depends_on: benchmark-returns-collector]`
- `universal_skills/skills/benchmark-tracking-error/SKILL.md:96` — `Step 3: Return Attribution Engine [depends_on: tracking-error-calculator]`
- `universal_skills/skills/benchmark-tracking-error/SKILL.md:103` — `Step 4: Drift Alert Dispatch [depends_on: return-attribution-engine]`
- `universal_skills/skills/benchmark-tracking-error/SKILL.md:110` — `Step 5: KG Persistence [depends_on: drift-alert-dispatch]`

Each named failure has one row in the failure recovery table at `universal_skills/skills/benchmark-tracking-error/SKILL.md:117`.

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

`python -m pytest -q tests/test_benchmark_tracking_error.py` and `uvx pre-commit run --files <changed files>`.

## Production caller chain

The entry point `scion_sdk.connector` (`pyproject.toml:150`) exposes the skills tree. The `universal-installer` skill installs it, and an agent loads `benchmark-tracking-error` by name. No path is deleted.

## Cross-repo seams

none: no row of this spec cites a row of another repository.
