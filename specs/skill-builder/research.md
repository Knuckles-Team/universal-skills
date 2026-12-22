# US-SKILL-BUILDER — Research

## Grounding

- `universal_skills/skills/skill-builder/scripts/init_skill.py` and `universal_skills/skills/skill-builder/scripts/package_skill.py` deliver US-SKILL-BUILDER-R001.1 today.
- `scripts/check_atomicity.py` delivers US-SKILL-BUILDER-R002 today.
- `tests/test_skill_builder.py` checks text only. The planned tests of US-SKILL-BUILDER-R001.1 to US-SKILL-BUILDER-R003 run the scripts.

## Assumptions

- A-1: A person decides about every skill change. Status: decided D-1. Decision: no automatic editor.

## Gap sweep

- crud: US-SKILL-BUILDER-R004
- consumers: US-SKILL-BUILDER-R004
- config: n/a: the builder has no settings
- docs: US-SKILL-BUILDER-R004
- observability: n/a: the engine records the proposal and its outcome
- security-privacy: US-SKILL-BUILDER-R001.1
- performance: n/a: the scripts read one skill
- deploy: n/a: the skill ships with the skill library
- non-goals: n/a: spec.md states them under Scope and interfaces

## Contradictions

- same-repo: none found
- cross-repo-index: none found
- constitution: none found
- ecosystem-boundaries: none found
- D-1: The edit is made by a person or by an agent that a person gave the approved proposal. The maintainer decided this on 2026-12-21.

## Alternatives

- An automatic editor that applies a finding. Rejected: every change needs a person.
- Close a finding when its pull request opens. Rejected: an unmerged change has no effect.

## Review

- Author: spec writer, group evolve
- Reviewer: open. The independent review of this spec has not run yet.
