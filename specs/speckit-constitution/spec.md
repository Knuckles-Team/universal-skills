# US-SPECKIT-CONSTITUTION — Create or update project constitution

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/speckit-constitution/`
Part: skills.library — Skill library
Depends-on: .specify/templates/constitution-template.md, .specify/memory/constitution.md.
Code: `tests/test_speckit_constitution.py`

## User Scenarios & Testing

### User Story 1 - Create or update .specify/memory/constitution.md (Priority: P1)

A repository needs a new or updated constitution at .specify/memory/constitution.md. The skill creates it from the template if absent, or updates it if present.

**Acceptance Scenarios**:.

1. **Given** a repository without a constitution, ** When** the skill runs speckit-constitution, ** Then** it creates .specify/memory/constitution.md from .specify/templates/constitution-template.md.
2. **Given** an existing constitution, ** When** the skill runs, ** Then** it applies requested updates while maintaining internal consistency.

### User Story 2 - Enforce constitution template structure (Priority: P1)

The constitution must follow the template structure with all required sections.

**Acceptance Scenarios**:.

1. **Given** the generated constitution, ** When** the test reads it, ** Then** it has all required sections from the template (Title, Vision & Mission, Core Principles, Governance, Quality Gates, Tech Stack & Standards).

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** the template is absent, ** When** the skill detects this, ** Then** it generates a constitution from first principles.
2. **Given** the user provides contradictory preferences, ** When** the skill detects this, ** Then** it notes the contradiction and asks for resolution.
3. **Given** the constitution update breaks internal consistency, ** When** the skill detects this, ** Then** it reconciles the changes and bumps the version.

## Edge Cases

- Template absent: generate from first principles.
- Contradictory preferences: note and ask for resolution.
- Inconsistent update: reconcile and bump version.

## Requirements

- **FR-001**: The skill creates or updates constitution.md from the template. Rows: `US-SPECKIT-CONSTITUTION-R001`, `US-SPECKIT-CONSTITUTION-R001.1` to `.2`.
- **FR-002**: The constitution follows the template structure. Rows: `US-SPECKIT-CONSTITUTION-R002`.
- **FR-003**: The skill has failure recovery cases. Rows: `US-SPECKIT-CONSTITUTION-R003`.

## Success Criteria

- **SC-001**: The constitution is created from the template. Rows: `US-SPECKIT-CONSTITUTION-R001.1`.
- **SC-002**: The constitution has all required template sections. Rows: `US-SPECKIT-CONSTITUTION-R002`.

## Assumptions

- .specify/templates/constitution-template.md exists.
- .specify/memory/ directory exists or can be created.

## Why a new spec

No spec owns the speckit-constitution capability that creates or updates the project constitution.

## Scope and interfaces

In scope: the speckit-constitution skill, its create/update flow, and failure recovery cases.

Out of scope: the constitution template, the existing constitution file, and the project-specific preferences.
