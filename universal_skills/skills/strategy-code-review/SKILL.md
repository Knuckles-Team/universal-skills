---
name: strategy-code-review
description: >-
  Loads strategy script files, audits logic for lookahead bias, checks index variables leaks, and generates quality reviews.
metadata:
  version: '1.9.0'
  spec_digest: '82f97609cf14e4f35dd792c6788ba8a3730cd05dd3be3d7c314e8ca75f1e18ea'
  version: '1.9.0'
  skill_type: workflow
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
---

# Strategy Code Review Workflow

**CONCEPT:EE-011**

Loads strategy script files, audits logic for lookahead bias, checks index variables leaks, and generates quality reviews.

<!-- spec:begin -->
## Goal

Loads strategy script files, audits logic for lookahead bias, checks index variables leaks, and generates quality reviews.

## Steps

1. Parse the strategy files with `graph_query` and `sx_search`.
   - Run: `graph_query`
   - Verify: `strategy-abstract-syntax-tree` lists the methods and properties.
2. Audit the logic with `graph_analyze` for lookahead bias and divide-by-zero.
   - Run: `graph_analyze`
   - Verify: `logic-anomaly-records` is returned, even if empty.
3. Test for information leakage and bad indexing with `graph_query` and `graph_analyze`.
   - Run: `graph_query`
   - Verify: `information-leakage-verdicts` has a verdict per finding.
4. Compile the review with `graph_write` and `document_tools`.
   - Run: `graph_write`
   - Verify: `strategy-review-dashboard` is produced.
5. Persist results with `graph_write` as typed nodes and edges.
   - Run: `graph_write`
   - Verify: A `graph_query` lookup of the new nodes returns the persisted records.

## Outputs

- A `graph_query` lookup of the new nodes returns the persisted records.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `strategy-abstract-syntax-tree` lists the methods and properties | Search again with `sx_search` using the exact file name, or ingest the repository first. |
| Step 2 fails | The check did not hold: `logic-anomaly-records` is returned, even if empty | Re-run the parse step and confirm the abstract syntax tree covers every file before auditing. |
| Step 3 fails | The check did not hold: `information-leakage-verdicts` has a verdict per finding | Stop, read the output of `graph_query`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `strategy-review-dashboard` is produced | Choose a writable output path and re-run the compile step. |
| Step 5 fails | The check did not hold: A `graph_query` lookup of the new nodes returns the persisted records | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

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
