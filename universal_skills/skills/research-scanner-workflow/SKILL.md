---
name: research-scanner-workflow
skill_type: workflow
description: >-
  Discover research papers using ScholarX and bulk ingest them into the Arbora Knowledge Graph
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
tags: [dev-workflows, research-scanner]
concept: CONCEPT:DEV-001
metadata:
  spec_digest: '196f4bdf2bbad168fc8eb04c0079da17ba97c99cac1091ddb19ac2e2e2fae156'
  version: '1.7.0'
---

# Research Scanner Workflow

**CONCEPT:DEV-001**

Discover research papers using ScholarX and bulk ingest them into the Arbora Knowledge Graph

## Steps

1. Ask the user for the research focus (`query`), lookback days, target sources and maximum results. Verify that each of those four parameters is stated before searching.
2. Search papers with `scholarx_search` using `action='search'`. Verify that the results list matches the requested sources and lookback window.
3. Submit the discovered paper IDs with `scholarx_download_papers` and poll `action='status'`. Verify that the queue status shows every ID as downloaded.
4. Ingest the PDFs into the Knowledge Graph with `mcp_arbora_graph_ingest` using `action='ingest'`. Verify that the ingest result reports the number of documents added.
5. Show the research summary and ingested paper details to the user as the `present-research-summary` output. Verify that each ingested paper appears in the summary.
6. Persist the results as typed nodes and edges with `graph_write`. Verify that a follow-up `graph_query` returns the new nodes linked to existing domain entities.

### Step 0: collect-research-request [skill: user-interaction]
**Agent**: `scanner-agent`
**Tools**: `rep_rm_workspace, rep_rm_git`

Get the user's research focus query, lookback days, specific target scientific sources (e.g., arxiv, biorxiv), and maximum results.

### Step 1: search-papers [skill: scholarx-mcp]
**Agent**: `builder-agent`
**Tools**: `rep_rm_projects`

Search for the research papers based on the search parameters using the `scholarx_search` action with `action='search'`.

### Step 2: download-papers [skill: scholarx-mcp]
**Agent**: `validator-agent`
**Tools**: `rep_rm_projects, gl_pipelines`

Submit bulk download jobs for the discovered paper IDs via `scholarx_download_papers`. Check the download queue status via `action='status'`.

### Step 3: Arbora
**Agent**: `publisher-agent`
**Tools**: `rep_rm_git, gl_merge_requests`

Ingest the newly downloaded research PDFs into the Knowledge Graph via the ingest action `mcp_arbora_graph_ingest` with `action='ingest'`.

### Step 4: present-research-summary [skill: user-interaction]
**Agent**: `scanner-agent`
**Tools**: `rep_rm_workspace, rep_rm_git`

Display the completed research summary and details of the ingested papers to the user.

### Step 5: KG Persistence [depends_on: Step 0, Step 4]
**Agent**: `publisher-agent`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Search returns no papers | The query or lookback window is too narrow | Widen the query or increase the lookback days and call `scholarx_search` again. |
| Downloads stay queued | The download queue is stalled | Check `action='status'`, remove failed IDs, and resubmit them with `scholarx_download_papers`. |
| Ingest reports zero documents | The PDFs were not downloaded or are unreadable | Confirm the downloads finished with `action='status'` before calling `mcp_arbora_graph_ingest` again. |
| `graph_write` persistence is rejected | A node has no type or no link target | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |

## Output
- Research Scanner results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — collect-research-request; Step 1 — search-papers; Step 2 — download-papers; Step 3 — Arbora; Step 4 — present-research-summary
- **After level 0:** Step 5 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Discover research papers with ScholarX and bulk ingest into KG

## Steps

1. Initialize mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.setup`
   - Verify: All inputs available
2. Execute mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.execute`
   - Verify: Output produced
3. Verify mcp-endpoint-oidc-tls-hardening results
   - Run: `mcp-endpoint-oidc-tls-hardening.verify`
   - Verify: Success criteria met
4. Complete step 1 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 1 completes successfully
5. Complete step 2 of mcp-installer
   - Run: `mcp_config`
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
- `mcp_arbora_graph_ingest`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
<!-- spec:end -->
