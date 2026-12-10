# US-SPECREADY — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

Add one atomic skill, `spec-red-team`, for readiness step 9. Extend the existing `speckit-plan` overlay with the readiness formula for authors. No code path changes. Both are skill text, checked by the existing skill gates and two bound tests.

## Technical Context

- **Language/Version**: Markdown skill text; Python 3.14 tests (floor 3.12)
- **Primary Dependencies**: none new
- **Storage**: N/A
- **Testing**: pytest, `tests/test_spec_red_team.py`
- **Target Platform**: any agent harness that loads `SKILL.md` folders
- **Project Type**: content library
- **Performance Goals**: skill body under 500 lines, description under 400 characters
- **Constraints**: atomic skill, portable frontmatter, no private data
- **Scale/Scope**: one new skill, one overlay section

## Constitution Check

- R-I, a skill is atomic and portable: pass, `spec-red-team` does one job and passes the frontmatter gates.
- R-II, paths are legal: pass, the new paths are short kebab-case names.
- R-III, the connector scaffold: not touched.

## Project Structure

```text
universal_skills/skills/spec-red-team/skill.spec.yml     new: the step spec
universal_skills/skills/spec-red-team/SKILL.md           new: compiled skill
universal_skills/skills/spec-red-team/evals/prompts.jsonl new: compiled prompts
universal_skills/overlays/speckit-plan/10-workspace.md   existing: readiness section
universal_skills/skills/speckit-plan/SKILL.md            existing: re-rendered
universal_skills/skills/speckit-plan/UPSTREAM.md         existing: overlay digest
.bumpversion.cfg                                         existing: one stanza
AGENTS.md                                                existing: flow table row
tests/test_spec_red_team.py                              new: bound tests
```

## Phase 0: Research

The grounding, assumptions and decisions are in [research.md](research.md).

## Phase 1: Design

The skill body has the sections Independence, Attacks, Closing findings, the compiled steps and Failure recovery. The attack list follows the standard's readiness formula. It adds the code-truth, invented-behaviour and public-text checks. The overlay section repeats the nine steps in one line each and links the standard.

### Design answers

- **Owner:** `spec-red-team` owns the review; the `speckit-plan` overlay owns the authoring guidance.
- **Cohesion:** the skill reviews one spec directory; it never authors rows.
- **Dependency direction:** the skills name the pipelines gate; the gate does not depend on the skills.
- **Interface depth:** one skill name, loaded by an agent.
- **Special cases:** an author who asks to review its own spec stops at step 1.
- **State:** none stored.
- **Environment:** the skill names `PIPELINES_READINESS_BLOCKING=1` only as the gate's own switch.

## Phase 2: Task approach

One task per row: the skill and its test, then the overlay and its test.

## Complexity Tracking

none

## Build contract

`python -m pytest -q tests/test_spec_red_team.py` and `uvx pre-commit run --files <changed files>`.

## Production caller chain

The entry point `scion_sdk.connector` (`pyproject.toml:144`) exposes the skills tree. The `universal-installer` skill installs it, and an agent loads `spec-red-team` or `speckit-plan` by name. No path is deleted.

## Cross-repo seams

none
