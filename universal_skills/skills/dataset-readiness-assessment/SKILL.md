---
name: dataset-readiness-assessment
domain: data-workflows
skill_type: workflow
description: Profile a dataset, validate it against reviewed quality rules, and produce
  an owner-confirmed data dictionary. Use when a local CSV, TSV, JSON, or JSON Lines
  dataset must be assessed before analysis, ingestion, governance review, or handoff.
agent: workflow-orchestrator
team_config:
  name: dataset_readiness_assessment_team
  task_pattern: Profile a dataset, validate it against reviewed quality rules, and
    produce an owner-confirmed data dictionary. Use when a local CSV, TSV, JSON, or
    JSON Lines dataset must be assessed before analysis, ingestion, governance review,
    or handoff.
  execution_mode: parallel
  specialist_ids:
  - profiling-specialist
  - quality-specialist
  - documentation-specialist
  tool_assignments:
    profiling-specialist:
    - dataset-profiler
    quality-specialist:
    - data-quality-auditor
    documentation-specialist:
    - data-dictionary-builder
license: MIT
tags:
- data
- readiness
- quality
- documentation
requires: []
metadata:
  spec_digest: 'b33acfef0c5f956ca45b273d5ad1870f7ba308ac710c55aa587919d5b7c03ce8'
  version: '1.7.0'
  author: Knuckles-Team
---

# Dataset Readiness Assessment Workflow

Profile a dataset, validate it against reviewed quality rules, and produce an owner-confirmed data dictionary. Use when a local CSV, TSV, JSON, or JSON Lines dataset must be assessed before analysis, ingestion, governance review, or handoff.

## Steps

1. Profile the dataset with the `dataset-profiler` skill (Step 1). Verify that the profile reports the row count, column names and inferred types, and that `ls` shows the dataset file exists.
2. Validate the dataset against the reviewed quality rules with the `data-quality-auditor` skill (Step 2). Verify that the audit lists each rule with a pass or fail and the affected columns.
3. Build the owner-confirmed data dictionary with the `data-dictionary-builder` skill (Step 3). Verify that every profiled column has a dictionary entry and an owner confirmation.

### Step 1: dataset-profiler [depends_on: none]
**Agent**: `profiling-specialist`
**Skill**: `dataset-profiler`

### Step 2: data-quality-auditor [depends_on: dataset-profiler]
**Agent**: `quality-specialist`
**Skill**: `data-quality-auditor`

### Step 3: data-dictionary-builder [depends_on: dataset-profiler]
**Agent**: `documentation-specialist`
**Skill**: `data-dictionary-builder`

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Profiler cannot read the file | Unsupported format or wrong delimiter or encoding | Check the file with `file <path>` and `head -n 3 <path>`, convert to UTF-8 CSV or JSON Lines, and profile again |
| Auditor reports no rules evaluated | No reviewed quality rules were supplied for the dataset | Provide the reviewed rule set path to Step 2 and rerun the audit |
| Dictionary has columns without an owner confirmation | The owner has not reviewed the draft entries | Send the draft to the data owner, record their answers, and regenerate the dictionary |


## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — dataset-profiler
- **After level 0:** Step 2 — data-quality-auditor; Step 3 — data-dictionary-builder

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Profile, validate, and produce a data dictionary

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

## Tool actions

Required:
- `graph_orchestrate`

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
