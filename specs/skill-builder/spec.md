# US-SKILL-BUILDER — Create, package and change one atomic skill

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MEDULLA-DECISION-ENGINE-R817.6`, `MEDULLA-DECISION-ENGINE-R817.8`.

## Delivery mapping

Component: `universal_skills/skills/skill-builder/`
Depends-on: the catalog checks of this repository and the engine proposals.
Code: `tests/test_skill_builder.py`

## User Scenarios & Testing

### User Story 1 - Create one self-contained skill (Priority: P1)

An author needs one new capability in the catalog. The builder scaffolds the skill, checks it and packages it. For a composition of several skills the author uses `skill-workflow-builder`.

**Acceptance Scenarios**:

1. **Given** a free name and a description, **When** the author runs the initializer, **Then** one skill directory exists with the asked folders only.
2. **Given** a skill with a step graph, **When** the author packages it, **Then** the packager refuses it and names the part.

### User Story 2 - Turn a finding into a better skill (Priority: P2)

The engine finds that a skill fails often. A person approves the proposal. An editor changes the skill through the normal checks, and the finding is closed with the merged commit.

**Acceptance Scenarios**:

1. **Given** an approved `refine` proposal, **When** the change is merged with its two receipts, **Then** the proposal holds the commit and is closed.
2. **Given** a change that brings no gain, **When** it is recorded, **Then** the engine refuses it and the proposal stays open.

### Edge Cases

- The domain directory is missing: the initializer creates it.
- The skill name is taken: the initializer refuses it.
- A finding is declined: it is closed with the reason.

## Requirements

- **FR-001**: One skill has one purpose and valid routing metadata. Rows: `US-SKILL-BUILDER-R001`, `US-SKILL-BUILDER-R001.1`.
- **FR-002**: A skill holds no workflow parts. Rows: `US-SKILL-BUILDER-R002`.
- **FR-003**: One user intent selects the whole skill. Rows: `US-SKILL-BUILDER-R003`.
- **FR-004**: An approved finding is one reviewed change with a recorded end. Rows: `US-SKILL-BUILDER-R004`.

## Success Criteria

- **SC-001**: A packaged skill passes every catalog check. Rows: `US-SKILL-BUILDER-R001.1`, `US-SKILL-BUILDER-R002`, `US-SKILL-BUILDER-R003`.
- **SC-002**: Every approved finding ends with a merged commit or a reason. Rows: `US-SKILL-BUILDER-R004`.

## Assumptions

- The catalog directory structure is available.

## Why a new spec

No other spec owns the skill-builder skill that creates, packages and changes one atomic skill.

## Scope and interfaces

In scope: the builder skill, its scripts and the path of an approved finding.

Out of scope: finding the friction, the approval and the gain (medulla), workflow skills and the content of each skill.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `US-SKILL-BUILDER-R001` | plan.md "Phase 1: Design" | T-R001 | |
| FR-002 | `US-SKILL-BUILDER-R002` | plan.md "Phase 1: Design" | T-R002 | |
| FR-003 | `US-SKILL-BUILDER-R003` | plan.md "Phase 1: Design" | T-R003 | |
| FR-004 | `US-SKILL-BUILDER-R004` | plan.md "Phase 1: Design" | T-R004 | |
