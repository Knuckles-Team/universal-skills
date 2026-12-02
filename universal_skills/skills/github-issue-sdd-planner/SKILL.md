---
name: github-issue-sdd-planner
skill_type: workflow
description: >-
  Retrieves reported issues for a repository from GitHub, validates their correctness, investigates their root cause, and generates high-fidelity Spec-Driven Development (SDD) specifications and implementation plans within the project's .specify/ workspace directory.
domain: development-workflows
agent: dev_ops_engineer
team_config:
  name: development_operations_team
  task_pattern: development workflow automation
  execution_mode: parallel
  specialist_ids:
    - scanner-agent
    - builder-agent
    - validator-agent
    - publisher-agent
  tool_assignments:
    scanner-agent: [rep_rm_workspace, rep_rm_git]
    builder-agent: [rep_rm_projects]
    validator-agent: [rep_rm_projects, gl_pipelines]
    publisher-agent: [rep_rm_git, gl_merge_requests]
tags: ['github', 'sdd', 'planning', 'speckit-specify', 'github-agent']
concept: CONCEPT:DEV-001
metadata:
  spec_digest: 'b50d1f59bda7b99d886140f24de4e370849536e83a7a98b38cbe7fe8cff61d2b'
  version: '1.7.0'
---

# Github Issue Sdd Planner Workflow

**CONCEPT:DEV-001**

Retrieves reported issues for a repository from GitHub, validates their correctness, investigates their root cause, and generates high-fidelity Spec-Driven Development (SDD) specifications and implementation plans within the project's .specify/ workspace directory.

## Steps

1. Retrieve open issues with the `scanner-agent` using `rep_rm_workspace` and `rep_rm_git`. Verify that `issues` lists the repository's open issues.
2. Validate issues with the `builder-agent` using `rep_rm_projects`. Verify that `root_cause_analysis` exists for each valid issue.
3. Generate specs with the `validator-agent`. Verify that `ls .specify/` shows a `spec.md` per validated issue.
4. Create the plan with the `publisher-agent`. Verify that `tasks_md` is present with dependencies and test tasks.
5. Persist to the Knowledge Graph with `graph_write`. Verify that `graph_query` returns the new nodes.

### Step 0: Github Agent
**Agent**: `scanner-agent`
**Tools**: `rep_rm_workspace, rep_rm_git`

Retrieve open issues for the target repository using the github_issues tool with target filters. Target/Repo: {{task}}
Expected: `issues, metadata`

### Step 1: Spec Verifier
**Agent**: `builder-agent`
**Tools**: `rep_rm_projects`

Validate and verify if the reported issues are valid. Investigate the root cause of valid issues by reading relevant source files and checking workspace logs.
Expected: `validation_report, root_cause_analysis`

### Step 2: Spec Generator
**Agent**: `validator-agent`
**Tools**: `rep_rm_projects, gl_pipelines`

Create high-fidelity Spec-Driven Development (SDD) spec.md files for the validated issues under the repository's .specify/ directory using standard spec templates.
Expected: `spec_markdown, specify_sync`

### Step 3: Speckit Tasks
**Agent**: `publisher-agent`
**Tools**: `rep_rm_git, gl_merge_requests`

Generate a comprehensive execution plan and a structured tasks checklist (tasks.md) mapping out dependencies, file changes, and testing tasks to implement the specs.
Expected: `implementation_plan, tasks_md`

### Step 4: KG Persistence [depends_on: speckit-tasks]
**Agent**: `publisher-agent`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| No issues returned | Wrong repository or filter | Check the target `{{task}}` value and rerun the retrieval. |
| `.specify/` missing | Repository not initialised | Create the directory with `mkdir -p .specify` and rerun spec generation. |
| Issue judged invalid | Cannot be reproduced | Record the reason and skip spec generation for it. |

## Output
- Github Issue Sdd Planner results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — Github Agent; Step 1 — Spec Verifier; Step 2 — Spec Generator; Step 3 — Task Planner
- **After level 0:** Step 4 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Retrieve GitHub issues and generate SDD specifications

## Steps

1. Initialize academic-alpha-scanner
   - Run: `academic-alpha-scanner.setup`
   - Verify: All inputs available
2. Execute academic-alpha-scanner
   - Run: `academic-alpha-scanner.execute`
   - Verify: Output produced
3. Verify academic-alpha-scanner results
   - Run: `academic-alpha-scanner.verify`
   - Verify: Success criteria met
4. Complete step 1 of agent-browser
   - Run: `agent-browser.step_1`
   - Verify: Step 1 completes successfully
5. Complete step 2 of agent-browser
   - Run: `agent-browser.step_2`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- `graph_query`
- `graph_orchestrate`
- `graph_write`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
<!-- spec:end -->
