---
name: strategy-code-review
skill_type: workflow
description: >-
  Loads strategy script files, audits logic for lookahead bias, checks index variables leaks, and generates quality reviews.
domain: finance-workflows
agent: quant_analyst
team_config:
  name: quantitative_trading_team
  task_pattern: quantitative analysis and financial computation
  execution_mode: parallel
  specialist_ids:
    - data-fetcher
    - compute-engine
    - risk-assessor
    - report-generator
  tool_assignments:
    data-fetcher: [graph_query, sx_search]
    compute-engine: [graph_analyze]
    risk-assessor: [graph_query, graph_analyze]
    report-generator: [graph_write, document_tools]
tags: [code-review, static-analysis, leakage-bias, qa]
concept: CONCEPT:EE-011
metadata:
  spec_digest: '9bb03526fa150e319a29d8924fda0e21624455f602b08c5219af5b21e0d7c542'
  version: '1.7.0'
---

# Strategy Code Review Workflow

**CONCEPT:EE-011**

Loads strategy script files, audits logic for lookahead bias, checks index variables leaks, and generates quality reviews.

## Steps

1. Parse the strategy files with `graph_query` and `sx_search`. Verify that `strategy-abstract-syntax-tree` lists the methods and properties.
2. Audit the logic with `graph_analyze` for lookahead bias and divide-by-zero. Verify that `logic-anomaly-records` is returned, even if empty.
3. Test for information leakage and bad indexing with `graph_query` and `graph_analyze`. Verify that `information-leakage-verdicts` has a verdict per finding.
4. Compile the review with `graph_write` and `document_tools`. Verify that `strategy-review-dashboard` is produced.
5. Persist results with `graph_write` as typed nodes and edges. Verify that a `graph_query` lookup of the new nodes returns the persisted records.

### Step 1: Strategy Parser
**Agent**: `data-fetcher`
**Tools**: `graph_query, sx_search`

Loads strategy code files and extracts methods and properties.
Expected: `strategy-abstract-syntax-tree`

### Step 2: Static Logic Reviewer [depends_on: strategy-parser]
**Agent**: `compute-engine`
**Tools**: `graph_analyze`

Audits trading logic for common bugs (like lookahead bias, divide-by-zero).
Expected: `logic-anomaly-records`

### Step 3: Leak Detector [depends_on: static-logic-reviewer]
**Agent**: `risk-assessor`
**Tools**: `graph_query, graph_analyze`

Tests execution logic for information leakage or bad indexing.
Expected: `information-leakage-verdicts`

### Step 4: Quality Report Compiler [depends_on: leak-detector]
**Agent**: `report-generator`
**Tools**: `graph_write, document_tools`

Compiles performance and security review report.
Expected: `strategy-review-dashboard`

### Step 5: KG Persistence [depends_on: quality-report-compiler]
**Agent**: `report-generator`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| No strategy files are found | Wrong path or strategy not ingested | Search again with `sx_search` using the exact file name, or ingest the repository first. |
| Anomaly list is empty for buggy code | Parser output was truncated | Re-run the parse step and confirm the abstract syntax tree covers every file before auditing. |
| Report generation fails | `document_tools` lacks write access | Choose a writable output path and re-run the compile step. |

## Output
- Strategy Code Review results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — Strategy Parser
- **After level 0:** Step 2 — Static Logic Reviewer
- **After level 1:** Step 3 — Leak Detector
- **After level 2:** Step 4 — Quality Report Compiler
- **After level 3:** Step 5 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Audit strategy scripts for lookahead bias and leakage

## Steps

1. Initialize skill-graph-builder
   - Run: `skill-graph-builder.setup`
   - Verify: All inputs available
2. Execute skill-graph-builder
   - Run: `skill-graph-builder.execute`
   - Verify: Output produced
3. Verify skill-graph-builder results
   - Run: `skill-graph-builder.verify`
   - Verify: Success criteria met
4. Complete step 1 of skill-workflow-builder
   - Run: `mcp_tool`
   - Verify: Step 1 completes successfully
5. Complete step 2 of skill-workflow-builder
   - Run: `mcp_tool`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- `graph_query`
- `graph_orchestrate`
- `graph_analyze`
- `graph_write`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - DAG has cycle: fix dependencies and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - DAG has cycle: fix dependencies and retry. |
<!-- spec:end -->
