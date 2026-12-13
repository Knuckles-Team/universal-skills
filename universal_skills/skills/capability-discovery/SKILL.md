---
name: capability-discovery
description: >-
  Discovery workflow that probes available capabilities across MCP servers. Tests tool introspection, not execution — useful for building capability maps.
metadata:
  version: '1.9.0'
  spec_digest: '9a43c13ad097fd3feb3cf66bda47e3f6ca1938365f369b6a17d1f600fb2aa80c'
  version: '1.9.0'
  skill_type: workflow
  domain: system-workflows
  agent: systems_engineer
  team_config:
    name: systems_operations_team
    task_pattern: system administration and management
    execution_mode: parallel
    specialist_ids:
      - scanner-agent
      - analyzer-agent
      - remediator-agent
    tool_assignments:
      scanner-agent: [tun_tm_system, tun_tm_remote]
      analyzer-agent: [graph_analyze, tun_tm_security]
      remediator-agent: [tun_tm_remote, tun_tm_inventory]
  tags: ['discovery', 'capabilities', 'introspection', 'meta']
  concept: CONCEPT:SYS-001
---

# Capability Discovery Workflow

**CONCEPT:SYS-001**

Discovery workflow that probes available capabilities across MCP servers. Tests tool introspection, not execution — useful for building capability maps.

<!-- spec:begin -->
## Goal

Discovery workflow that probes available capabilities across MCP servers.

## Steps

1. Probe the transcription capability of the audio transcriber server by asking for the `transcribe_audio` tool description (Step 0).
   - Run: `transcribe_audio`
   - Verify: The reply mentions both `transcribe` and `audio`.
2. Probe the data science server for its tools and parameters through the `analyzer-agent` tools `graph_analyze` and `tun_tm_security` (Step 1).
   - Run: `analyzer-agent`
   - Verify: The reply names a `dataset` parameter and at least one tool.
3. Probe the research paper server for its available sources via `tun_tm_remote` and `tun_tm_inventory` (Step 2).
   - Run: `tun_tm_remote`
   - Verify: The reply lists at least one `source`.
4. Persist the discovered capability map with `graph_write` (Step 3).
   - Run: `graph_write`
   - Verify: The written nodes are returned by a `graph_query` lookup for the workflow run.

## Outputs

- The written nodes are returned by a `graph_query` lookup for the workflow run.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The reply mentions both `transcribe` and `audio` | Compare against the server's tool list, update the expected keywords in the Step to the real tool name, and record the mismatch in the report |
| Step 2 fails | The check did not hold: The reply names a `dataset` parameter and at least one tool | Compare against the server's tool list, update the expected keywords in the Step to the real tool name, and record the mismatch in the report |
| Step 3 fails | The check did not hold: The reply lists at least one `source` | Compare against the server's tool list, update the expected keywords in the Step to the real tool name, and record the mismatch in the report |
| Step 4 fails | The check did not hold: The written nodes are returned by a `graph_query` lookup for the workflow run | Confirm arbora is reachable with `graph_query`, grant the write scope, and resubmit Step 3 |
<!-- spec:end -->

### Step 0: Audio Transcriber
**Agent**: `scanner-agent`
**Tools**: `tun_tm_system, tun_tm_remote`

Describe the capabilities of the transcribe_audio tool
Expected: `transcribe, audio`

### Step 1: Data Science Mcp
**Agent**: `analyzer-agent`
**Tools**: `graph_analyze, tun_tm_security`

Describe the available data science tools and their parameters
Expected: `dataset, tool`

### Step 2: Scholarx Mcp
**Agent**: `remediator-agent`
**Tools**: `tun_tm_remote, tun_tm_inventory`

List available research paper sources
Expected: `source`

### Step 3: KG Persistence [depends_on: scholarx-mcp]
**Agent**: `remediator-agent`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| A probe returns an empty capability list | The target MCP server is not registered or is unreachable from the agent | Check the server entry in the MCP config, restart the server process, and rerun only the failed probe step after the config is corrected |
| Reply lacks the expected keywords (`transcribe`, `dataset`, `source`) | The server exposes the tool under a different name or version | Compare against the server's tool list, update the expected keywords in the Step to the real tool name, and record the mismatch in the report |
| `graph_write` is rejected | The arbora KG is unreachable or the agent lacks write scope | Confirm arbora is reachable with `graph_query`, grant the write scope, and resubmit Step 3 |


## Output
- Capability Discovery results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — Audio Transcriber; Step 1 — Data Science Mcp; Step 2 — Scholarx Mcp
- **After level 0:** Step 3 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
