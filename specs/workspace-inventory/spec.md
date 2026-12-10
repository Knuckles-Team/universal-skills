# US-WORKSPACE-INVENTORY — Full workspace discovery: actions, repositories, project structure

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/workspace-inventory/`
Part: skills.library — Skill library
Depends-on: scanner-agent, builder-agent (specialist agents with tools).
Code: `tests/test_workspace_inventory.py`

## User Scanners & Testing

### User Story 1 - List workspace actions, managed repositories, and validate project structure (Priority: P1)

A dev-ops engineer needs full workspace discovery: list available workspace actions, managed repositories, and validate project structure.

**Acceptance Scanners**.

1. **Given** a workspace to inventory, ** When** the engineer loads workspace-inventory, ** Then** it lists workspace actions (scanner-agent with rm_workspace_* tools, action list returned), lists managed repositories (builder-agent with rep_rm_projects, each repository listed with status), and persists results (graph_write as typed nodes and edges, graph_query returns persisted records).

## Edge Cases

- Workspace action list empty: retry with different workspace path.
- Repository listing fails: retry with different filter.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes three steps across two specialist agents in parallel mode. Rows: `US-WORKSPACE-INVENTORY-R001`, `US-WORKSPACE-INVENTORY-R001.1` to `.3`.
- **FR-002**: The workflow enforces repository status reporting. Rows: `US-WORKSPACE-INVENTORY-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-WORKSPACE-INVENTORY-R003`.

## Success Criteria

- **SC-001**: The workflow lists actions, lists repositories, and persists. Rows: `US-WORKSPACE-INVENTORY-R001.1` through `.3`.
- **SC-002**: Each repository is listed with status. Rows: `US-WORKSPACE-INVENTORY-R002`.

## Assumptions

- The dev-ops-engineer agent is available.
- Repository-manager MCP is accessible.

## Why a new spec

No spec owns the workspace-inventory skill that performs full workspace discovery.

## Scope and interfaces

In scope: the workspace-inventory skill and its three steps across two specialist agents.

Out of scope: the individual workspace actions, the repository-manager MCP, and the Knowledge Graph.
