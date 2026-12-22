# US-SKILL-BUILDER — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

The builder creates and changes one skill. The live callers are an author and an agent that follow `SKILL.md`. The scripts and the catalog checks exist. The new part is the section that turns an approved finding into one reviewed change.

## Technical Context

- **Language/Version**: Python 3.14 standard, 3.12 floor
- **Primary Dependencies**: Python standard library
- **Storage**: none; the engine holds the proposals
- **Testing**: pytest (`uv run pytest`) with a stub engine
- **Target Platform**: Linux, macOS and Windows
- **Project Type**: skill library
- **Performance Goals**: the scripts end within 5 s for one skill
- **Constraints**: no script edits a skill by itself
- **Scale/Scope**: one skill for one change

## Constitution Check

- I One owner per concept: pass. The engine owns findings and gains. The builder owns the edit.
- II Extend before you create: pass. One section is added to an existing skill.
- XXIV Complete rows: pass. Every leaf row holds a caller chain, a shape and a test.
- XXI Public files stay portable: pass. No host, person or product is named.
- R-I A skill is atomic and portable: pass. The builder does one job.

## Project Structure

```text
universal_skills/skills/skill-builder/SKILL.md                    existing  gains the section for a finding
universal_skills/skills/skill-builder/scripts/init_skill.py       existing  scaffold
universal_skills/skills/skill-builder/scripts/package_skill.py    existing  checks and archive
tests/test_skill_builder.py                                       existing  row tests
```

## Phase 0: Research

The decisions are in [research.md](research.md).

## Phase 1: Design

- **Owner.** universal-skills. The builder owns the steps of an edit.
- **Cohesion.** Create, change and package are one procedure over one skill.
- **Dependency direction.** The builder calls the engine. Nothing in the platform imports the builder.
- **Interface depth.** One input for a change: the approved proposal.
- **Special cases.** `retire` has no new text, so it needs the new place of each step in place of two receipts.
- **State.** None in the skill. The proposal is the state.
- **Environment.** The scripts read arguments only.

The path of a finding: the engine files the proposal, a person approves it, an editor makes the change, the hooks and a reviewer check it, the merge is recorded on the proposal. The engine then compares the next window with the old one (`MEDULLA-DECISION-ENGINE-R817.6`).

## Phase 2: Task approach

The tests of the existing scripts come first. The new section follows, when the engine row for skill findings is served.

## Complexity Tracking

None. The constitution check passed with no violation.

## Build contract

The change must meet the gate thresholds of the organization constitution.

- Cyclomatic complexity 10 and cognitive complexity 15 per function.
- Words per sentence 20.
- Clone similarity 0.85 blocking at 40 tokens.

Repository commands: `uv run pytest tests/test_skill_builder.py` and `pre-commit run --all-files`.

## Production caller chain

An agent loads `universal_skills/skills/skill-builder/SKILL.md` and follows its steps. The commit hooks run the catalog checks.

## Cross-repo seams

- Skill findings: `MEDULLA-DECISION-ENGINE-R817.8` and `MEDULLA-DECISION-ENGINE-R817.6` provide, `US-SKILL-BUILDER-R004` consumes. Contract: [contracts/skill-finding.md](contracts/skill-finding.md).
