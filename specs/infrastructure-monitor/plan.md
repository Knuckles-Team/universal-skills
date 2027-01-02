# US-INFRASTRUCTURE-MONITOR — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

Continuous infrastructure health monitoring (Cron). The capability is the text of one workflow skill in `universal_skills/skills/infrastructure-monitor/`. An agent loads it by name. Bound tests in `tests/test_infrastructure_monitor.py` read the skill text. No code path changes with this plan.

## Technical Context

- **Language/Version**: Markdown skill text; Python 3.14 tests (floor 3.12)
- **Primary Dependencies**: `portainer, langfuse, systems_manager, technitium_dns, graph_write (tools)`
- **Storage**: none in this repository
- **Testing**: pytest, `tests/test_infrastructure_monitor.py`
- **Target Platform**: any agent harness that loads `SKILL.md` folders
- **Project Type**: content library
- **Performance Goals**: N/A
- **Constraints**: one job per skill, portable frontmatter, no private data
- **Scale/Scope**: one skill, 14 rows

## Constitution Check

- R-I, a skill is atomic and portable: pass, one skill folder with its own frontmatter and trigger.
- R-II, paths are legal: pass, the paths below are short kebab-case names.
- R-III, the connector scaffold: not touched.

## Project Structure

```text
universal_skills/skills/infrastructure-monitor/SKILL.md         existing: the skill text
universal_skills/skills/infrastructure-monitor/evals/           existing
universal_skills/skills/infrastructure-monitor/references/      existing
universal_skills/skills/infrastructure-monitor/skill.spec.yml   existing
tests/test_infrastructure_monitor.py                            existing: bound tests
```

## Phase 0: Research

no unknowns

## Phase 1: Design

The skill declares these steps. Each line names the step heading and its place in the skill.

- `universal_skills/skills/infrastructure-monitor/SKILL.md:27` — `Step 1: container-health`
- `universal_skills/skills/infrastructure-monitor/SKILL.md:31` — `Step 2: error-traces`
- `universal_skills/skills/infrastructure-monitor/SKILL.md:35` — `Step 3: system-resources`
- `universal_skills/skills/infrastructure-monitor/SKILL.md:39` — `Step 4: dns-check`
- `universal_skills/skills/infrastructure-monitor/SKILL.md:43` — `Step 5: kg-persist`
- `universal_skills/skills/infrastructure-monitor/SKILL.md:47` — `Step 6: discover`

Each named failure has one row in the failure recovery table at `universal_skills/skills/infrastructure-monitor/SKILL.md:102`.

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

`python -m pytest -q tests/test_infrastructure_monitor.py` and `uvx pre-commit run --files <changed files>`.

## Production caller chain

The entry point `scion_sdk.connector` (`pyproject.toml:150`) exposes the skills tree. The `universal-installer` skill installs it, and an agent loads `infrastructure-monitor` by name. No path is deleted.

## Cross-repo seams

none: no row of this spec cites a row of another repository.
