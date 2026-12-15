# US-SERVICE-DEPLOYMENT-ORCHESTRATOR — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

File the shipped `service-deployment-orchestrator` skill: 4 leaf rows bound to the generic checks in `tests/test_service_deployment_orchestrator.py`, plus 1 rollup parents. No code changes; the skill ships at `universal_skills/skills/service-deployment-orchestrator/`.

## Technical Context

- **Language/Version**: Markdown skill text; Python tests under the repository floor 3.12
- **Primary Dependencies**: none new; pytest reads the skill file
- **Storage**: N/A
- **Testing**: pytest; `tests/test_service_deployment_orchestrator.py` binds every leaf row
- **Target Platform**: any agent harness that loads `SKILL.md` folders
- **Project Type**: content library
- **Performance Goals**: N/A
- **Constraints**: the skill is atomic and portable; the rows file shipped behaviour only
- **Scale/Scope**: one shipped skill, 5 rows

## Constitution Check

- R-I, a skill is atomic and portable: pass, `service-deployment-orchestrator` does one job and passes the frontmatter gates.
- R-II, paths are legal: pass, the new spec files stay within the path and name limits.
- R-III, the connector scaffold: not touched.

## Project Structure

```text
specs/service-deployment-orchestrator/spec.md                    existing: the workflow narrative
specs/service-deployment-orchestrator/requirements.md            new: the filed rows
specs/service-deployment-orchestrator/plan.md                    new: this plan
specs/service-deployment-orchestrator/tasks.md                    new: one task per leaf row
specs/service-deployment-orchestrator/test-spec.md               new: the test map and failure modes
specs/service-deployment-orchestrator/research.md                new: grounding, assumptions and review
specs/service-deployment-orchestrator/checklists/requirements.md new: the quality checklist
specs/README.md                         existing: the index entry
universal_skills/skills/service-deployment-orchestrator/SKILL.md existing: the shipped skill
tests/test_service_deployment_orchestrator.py                             existing: the bound tests
```

## Phase 0: Research

The grounding, assumptions and gap sweep are in [research.md](research.md).

## Phase 1: Design

The rows file the shipped skill as it stands. No code changes and no new skill.

### Design answers

- **Owner:** the family owns its rows; `tests/test_service_deployment_orchestrator.py` owns the bound checks.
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

`python -m pytest -q tests/test_service_deployment_orchestrator.py` proves every leaf row. `uvx pre-commit run --files specs/service-deployment-orchestrator` runs the repository hooks. No new gate and no duplicate implementation.

## Production caller chain

The entry point `pyproject.toml:151` exposes the package skills tree. The `install-universal` command (`pyproject.toml:145`) installs it. An agent loads `service-deployment-orchestrator` by name and reads `universal_skills/skills/service-deployment-orchestrator/SKILL.md`. No path is deleted.

## Cross-repo seams

none
