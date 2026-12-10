# US-GITHUB-ISSUE-SDD-PLANNER — Retrieve GitHub issues and generate SDD specifications

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/github-issue-sdd-planner/`
Part: skills.library — Skill library
Depends-on: scanner-agent, builder-agent, validator-agent, publisher-agent (specialist agents with tools).
Code: `tests/test_github_issue_sdd_planner.py`

## User Scanners & Testing

### User Story 1 - Retrieve issues, validate, generate SDD specs, create plan, and persist (Priority: P1)

A dev-ops engineer needs to retrieve reported issues for a repository from GitHub, validate their correctness, investigate root causes, and generate high-fidelity Spec-Driven Development (SDD) specifications and implementation plans within .specify/ workspace.

**Acceptance Scanners**.

1. **Given** a target repository, ** When** the engineer loads github-issue-sdd-planner, ** Then** it retrieves open issues (scanner-agent with rep_rm_workspace/rep_rm_git, issues lists repository's open issues), validates issues (builder-agent with rep_rm_projects, root_cause_analysis exists for each valid issue), generates specs (validator-agent, ls .specify/ shows a spec.md per validated issue), creates the plan (publisher-agent, tasks_md is present with dependencies and test tasks), and persists to the KG (graph_write, graph_query returns new nodes).

## Edge Cases

- No open issues: report and exit.
- Root cause analysis fails: retry with different analysis parameters.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents in parallel mode. Rows: `US-GITHUB-ISSUE-SDD-PLANNER-R001`, `US-GITHUB-ISSUE-SDD-PLANNER-R001.1` to `.5`.
- **FR-002**: The workflow validates issues before generating specs. Rows: `US-GITHUB-ISSUE-SDD-PLANNER-R002`.
- **FR-003**: The workflow persists to the Knowledge Graph. Rows: `US-GITHUB-ISSUE-SDD-PLANNER-R003`.

## Success Criteria

- **SC-001**: The workflow retrieves, validates, generates specs, creates plan, and persists. Rows: `US-GITHUB-ISSUE-SDD-PLANNER-R001.1` through `.5`.
- **SC-002**: Root cause analysis is performed for each valid issue. Rows: `US-GITHUB-ISSUE-SDD-PLANNER-R002`.

## Assumptions

- The dev-ops-engineer agent is available.
- GitHub repository tools are accessible.

## Why a new spec

No spec owns the github-issue-sdd-planner skill that retrieves GitHub issues and generates SDD specifications.

## Scope and interfaces

In scope: the github-issue-sdd-planner skill and its five steps across four specialist agents.

Out of scope: the individual GitHub issues, the repository-manager tools, and the Knowledge Graph.
