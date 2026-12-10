# US-SKILL-BUILDER — Scaffold and package one atomic skill in the universal-skills catalog

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CORE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/skill-builder/`
Part: skills.library — Skill library
Depends-on: universal-skills catalog directory structure, routing metadata.
Code: `tests/test_skill_builder.py`

## User Scanners & Testing

### User Story 1 - Create one self-contained atomic skill with valid routing metadata (Priority: P1)

An operator needs to scaffold and package one atomic skill in the universal-skills catalog with valid routing metadata and only the resource directories it needs. Use when creating a new reusable capability or repairing the structure of an existing atomic skill. Do not use for ordered or parallel compositions of multiple capabilities; use skill-workflow-builder instead.

**Acceptance Scanners**.

1. **Given** an atomic skill to create, ** When** the operator loads skill-builder, ** Then** it creates one self-contained capability under universal_skills/<domain>/<skill-name>/, keeps the trigger surface narrow (one user intent selects the whole skill), preserves atomicity (one purpose, one primary capability, no DAG headings/depends_on/team_config/specialist blocks, moves compositions to domain-workflows with skill-workflow-builder), and keeps package-owned behavior in the owning agent package.

## Edge Cases

- Domain directory missing: create it.
- Skill name conflicts: use a unique name.
- Routing metadata invalid: fix and retry.

## Requirements

- **FR-001**: The workflow enforces one purpose and one primary capability. Rows: `US-SKILL-BUILDER-R001`, `US-SKILL-BUILDER-R001.1` to `.1`.
- **FR-002**: The workflow enforces no DAG headings/depends_on/team_config/specialist blocks. Rows: `US-SKILL-BUILDER-R002`.
- **FR-003**: The workflow enforces narrow trigger surface (one user intent). Rows: `US-SKILL-BUILDER-R003`.

## Success Criteria

- **SC-001**: The workflow creates a self-contained atomic skill. Rows: `US-SKILL-BUILDER-R001.1` through `.1`.
- **SC-002**: No DAG headings/depends_on/team_config/specialist blocks in atomic skill. Rows: `US-SKILL-BUILDER-R002`.

## Assumptions

- The universal-skills catalog directory structure is available.

## Why a new spec

No spec owns the skill-builder skill that scaffolds and packages one atomic skill.

## Scope and interfaces

In scope: the skill-builder skill and its atomic skill creation steps.

Out of scope: the individual skill files, the universal-skills catalog, and the routing metadata.
