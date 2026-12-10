# US-SKILL-WORKFLOW-BUILDER — Scaffold and validate dual-mode workflow with DAG

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `AGENT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/skill-workflow-builder/`
Part: skills.library — Skill library
Depends-on: workflow DAG builder, atomic skills catalog, team config generator.
Code: `tests/test_skill_workflow_builder.py`

## User Scanners & Testing

### User Story 1 - Scaffold a dependency-ordered workflow with DAG validation (Priority: P1)

An operator needs to scaffold and validate a dependency-ordered workflow that groups existing atomic skills or explicitly named MCP tools: define the DAG with step JSON bindings, generate matching team configuration, and validate native execution waves with arbora delegation.

**Acceptance Scanners**.

1. **Given** a workflow definition, ** When** the operator loads skill-workflow-builder, ** Then** it creates a pure composition under universal_skills/<domain>-workflows/<workflow-name>/, defines steps as a JSON list (skill for catalog skill or mcp_tool for MCP tool, never both), handles dependencies by earlier node name or Step N, and validates the DAG with team config and arbora delegation.

## Edge Cases

- Step references unresolved skill: add package to node and requires in frontmatter.
- DAG has cycle: fix dependencies and retry.
- Team config generation fails: check specialist_ids and retry.

## Requirements

- **FR-001**: The workflow invokes one step with DAG definition and validation. Rows: `US-SKILL-WORKFLOW-BUILDER-R001`, `US-SKILL-WORKFLOW-BUILDER-R001.1` to `.5`.
- **FR-002**: The workflow enforces atomicity: each node binds to exactly one skill or one MCP tool. Rows: `US-SKILL-WORKFLOW-BUILDER-R002`.
- **FR-003**: The workflow validates DAG integrity and execution waves. Rows: `US-SKILL-WORKFLOW-BUILDER-R003`.

## Success Criteria

- **SC-001**: The workflow scaffolds the workflow, defines DAG, and validates. Rows: `US-SKILL-WORKFLOW-BUILDER-R001.1` through `.5`.
- **SC-002**: Each node binds to exactly one skill or MCP tool. Rows: `US-SKILL-WORKFLOW-BUILDER-R002`.

## Assumptions

- The workflow builder tool is available.
- The target domain directory exists.

## Why a new spec

No spec owns the skill-workflow-builder skill that scaffolds and validates dual-mode workflows with DAG.

## Scope and interfaces

In scope: the skill-workflow-builder skill and its DAG definition and validation steps.

Out of scope: the individual workflow steps, the DAG builder, and the atomic skills.
