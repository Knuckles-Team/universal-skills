# US-CONSTITUTION-GENERATOR — Create or update project constitution.md

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `PIPELINES-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/constitution-generator/`
Part: skills.library — Skill library
Depends-on: meristem SDDManager (for structured constitution persistence).
Code: `tests/test_constitution_generator.py`

## User Scenarios & Testing

### User Story 1 - Create or update constitution.md for a project (Priority: P1)

A Senior Product Engineer needs to establish or refine the "rules of engagement" for a project by creating or updating `constitution.md` in SDD (Spec-Driven Development). The constitution governs all future specifications, plans, and implementations.

**Acceptance Scenarios**:.

1. **Given** a project, **When** the constitution-generator skill runs, **Then** it checks if constitution.md exists, collects user intent and existing context, drafts a six-part constitution (Title, Vision & Mission, Core Principles, Governance, Quality Gates, Tech Stack & Standards), persists the structured state as ProjectConstitution JSON via SDDManager, and validates every normative statement is actionable.

### User Story 2 - Ensure self-governing and authority (Priority: P1)

The constitution must define how it can be changed. Once established, all `/sdd.*` tools MUST respect the constitution.

**Acceptance Scenarios**:.

1. **Given** the generated constitution, **When** the test reads it, **Then** it finds the self-governing clause (defines its own amendment process) and the authority clause (conflict between feature spec and constitution resolved in favor of constitution).

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares three failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** SDDManager import fails, **When** the workflow detects this, **Then** it installs meristem or activates the project venv and repeats the persistence step.
2. **Given** the update contradicts an existing principle, **When** the workflow detects this, **Then** it rereads the file, reconciles the conflict, and bumps the constitution version.
3. **Given** JSON and markdown disagree, **When** the workflow detects this, **Then** it regenerates the JSON from the final markdown and compares principle counts.

## Edge Cases

- SDDManager import fails: install meristem or activate venv, repeat persistence.
- Update contradicts existing principle: reread, reconcile, bump version.
- JSON and markdown disagree: regenerate JSON from final markdown.

## Requirements

- **FR-001**: The skill creates or updates constitution.md with the six-part structure. Rows: `US-CONSTITUTION-GENERATOR-R001`, `US-CONSTITUTION-GENERATOR-R001.1` to `.5`.
- **FR-002**: The constitution defines its own amendment process. Rows: `US-CONSTITUTION-GENERATOR-R002`.
- **FR-003**: The skill persists structured state as ProjectConstitution JSON. Rows: `US-CONSTITUTION-GENERATOR-R003`.
- **FR-004**: The skill has three failure recovery cases. Rows: `US-CONSTITUTION-GENERATOR-R004`, `US-CONSTITUTION-GENERATOR-R004.1` to `.3`.

## Success Criteria

- **SC-001**: The constitution has all six required sections. Rows: `US-CONSTITUTION-GENERATOR-R001.1` through `.5`.
- **SC-002**: The constitution defines its own amendment process. Rows: `US-CONSTITUTION-GENERATOR-R002`.
- **SC-003**: The ProjectConstitution JSON is consistent with the markdown file. Rows: `US-CONSTITUTION-GENERATOR-R003`.

## Assumptions

- The meristem SDDManager is available for structured constitution persistence.
- The project root (or agent_data/ directory) is accessible.

## Why a new spec

No spec owns the constitution-generator skill that creates or updates project governance rules and principles in SDD format.

## Scope and interfaces

In scope: the constitution-generator skill, its five steps, and three failure recovery cases.

Out of scope: the meristem SDDManager, the individual projects being configured, and the `/sdd.*` tools.
