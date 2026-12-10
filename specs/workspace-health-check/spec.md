# US-WORKSPACE-HEALTH-CHECK — Combined workspace and system health validation

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/workspace-health-check/`
Part: skills.library — Skill library
Depends-on: scanner-agent, builder-agent, validator-agent (specialist agents with tools).
Code: `tests/test_workspace_health_check.py`

## User Scanners & Testing

### User Story 1 - Check workspace state alongside system resources (Priority: P1)

A dev-ops engineer needs a combined workspace + system health validation: check repository state alongside system resources (memory, CPU, disk usage).

**Acceptance Scanners**.

1. **Given** a workspace to check, ** When** the engineer loads workspace-health-check, ** Then** it lists workspace actions and configuration (scanner-agent with rep_rm_workspace, action list returned), reads memory and CPU (builder-agent with systems-manager, both values present), checks disk usage (df -h <workspace-path>, usage percentage reported), and persists results (validator-agent with graph_write as typed nodes and edges, graph_query returns persisted records).

## Edge Cases

- Workspace action list empty: retry with different workspace path.
- System resource read fails: retry with different metrics source.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes four steps across three specialist agents in parallel mode. Rows: `US-WORKSPACE-HEALTH-CHECK-R001`, `US-WORKSPACE-HEALTH-CHECK-R001.1` to `.4`.
- **FR-002**: The workflow enforces memory and CPU value presence. Rows: `US-WORKSPACE-HEALTH-CHECK-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-WORKSPACE-HEALTH-CHECK-R003`.

## Success Criteria

- **SC-001**: The workflow checks workspace, reads resources, checks disk, and persists. Rows: `US-WORKSPACE-HEALTH-CHECK-R001.1` through `.4`.
- **SC-002**: Memory and CPU values are both present. Rows: `US-WORKSPACE-HEALTH-CHECK-R002`.

## Assumptions

- The dev-ops-engineer agent is available.
- Repository-manager MCP and systems-manager are accessible.

## Why a new spec

No spec owns the workspace-health-check skill that validates workspace and system health.

## Scope and interfaces

In scope: the workspace-health-check skill and its four steps across three specialist agents.

Out of scope: the individual workspace actions, the repository-manager MCP, and the Knowledge Graph.
