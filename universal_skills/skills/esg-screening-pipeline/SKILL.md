---
name: esg-screening-pipeline
skill_type: workflow
description: >-
  Gather publicly disclosed ESG (environmental, social, governance) signals for a
  supplied company universe and structure them into a normalized, validated
  dataset. Use when a researcher needs raw ESG disclosure data assembled for
  downstream screening; this workflow does not compute a proprietary ESG score
  or rating.
domain: finance-workflows
license: MIT
requires: []
agent: quant-workflow-orchestrator
team_config:
  name: esg-screening-pipeline-team
  task_pattern: public ESG disclosure gathering and validated normalization
  execution_mode: sequential
  specialist_ids:
    - web-search
    - quant-data-ingest
    - data-quality-auditor
tags: [finance, esg, screening, ingestion]
concept: CONCEPT:EE-011
metadata:
  spec_digest: '181bbf920e921f7cb6d0de499bf6cae4a078534611b0cf3f3649657a4805d84d'
  version: '1.7.0'
  author: Knuckles-Team
---

# ESG Screening Pipeline Workflow

Compose the named atomic skills without adding scoring logic here.

## Inputs

Provide the company universe and the ESG disclosure categories of interest.

## Steps

1. Locate ESG disclosures by invoking `$web-search` with the company universe and categories. Verify that `esg_source_packet` has a source link for each company covered.
2. Normalize the data by invoking `$quant-data-ingest` with `esg_source_packet`. Verify that `normalized_esg_dataset` is stored in Timeseries Memory.
3. Audit quality by invoking `$data-quality-auditor` with `normalized_esg_dataset` and the rule set. Verify that `quality_report` lists pass or fail for each rule.

### Step 0: web-search [skill: web-search]

Invoke `$web-search` with the workflow inputs to locate publicly
disclosed ESG reports and filings for the universe.

Expected: `esg_source_packet`

### Step 1: quant-data-ingest [skill: quant-data-ingest] [depends_on: Step 0]

Invoke `$quant-data-ingest` with `esg_source_packet` to normalize the
disclosed data into the Timeseries Memory backend.

Expected: `normalized_esg_dataset`

### Step 2: data-quality-auditor [skill: data-quality-auditor] [depends_on: Step 1]

Invoke `$data-quality-auditor` with `normalized_esg_dataset` and the
declared rule set.

Expected: `quality_report`

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| A company has no disclosure | No public ESG report exists | Record the gap in `quality_report` and do not infer values. |
| `quality_report` shows many rule failures | Source packets used mismatched units or formats | Fix the normalization in `$quant-data-ingest` and rerun the audit. |
| Request to compute an ESG score | Out of scope | Decline, since the workflow outputs only the dataset and report. |

## Output

Return `normalized_esg_dataset` and `quality_report`. Does not compute or assert
a proprietary ESG score.

## Execution

- **Run first:** Step 0 — `$web-search`.
- **After level 0:** Step 1 — `$quant-data-ingest`.
- **After level 1:** Step 2 — `$data-quality-auditor`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Public ESG disclosure gathering and normalization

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
- 004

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
