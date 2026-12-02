---
name: qbittorrent-download-adder
skill_type: workflow
description: >-
  Prompts the user for a torrent/magnet download link and custom save parameters, then schedules and starts the download on qBittorrent.
domain: infrastructure-workflows
agent: infrastructure_operator
team_config:
  name: infrastructure_ops_team
  task_pattern: infrastructure deployment and operations
  execution_mode: parallel
  specialist_ids:
    - discovery-agent
    - deployer-agent
  tool_assignments:
    discovery-agent: [tun_tm_system, tun_tm_hosts]
    deployer-agent: [pt_stack, cnt_cm_compose_operations]
tags: ['qbittorrent', 'torrents', 'adder', 'downloads', 'qbittorrent-agent']
concept: CONCEPT:INFRA-001
metadata:
  spec_digest: 'c0d613fc2af47fe96a34a60995ebe54736e2475cb894f624904adfc3f2a0d486'
  version: '1.7.0'
---

# Qbittorrent Download Adder Workflow

**CONCEPT:INFRA-001**

Prompts the user for a torrent/magnet download link and custom save parameters, then schedules and starts the download on qBittorrent.

## Steps

1. Ask the user for the magnet link or torrent URL, save category and queue priority. Verify that `download_link` and `save_category` are provided and confirmed.
2. Add the torrent with `qbittorrent_torrents` using the `add_new_torrent` action. Verify that `addition_result` reports success and that `get_torrent_list` shows the new torrent.
3. Persist the results as typed nodes and edges with `graph_write`. Verify that a follow-up `graph_query` returns the new nodes linked to existing domain entities.

### Step 0: User Interaction
**Agent**: `discovery-agent`
**Tools**: `tun_tm_system, tun_tm_hosts`

Prompt the user for the magnet link, torrent URL, custom save path category, and queue priorities.
Expected: `download_link, save_category, start_immediately`

### Step 1: Qbittorrent Agent
**Agent**: `deployer-agent`
**Tools**: `pt_stack, cnt_cm_compose_operations`

Schedule the new download by calling qbittorrent_torrents with the add_new_torrent action, passing the target link and parameters.
Expected: `addition_result`

### Step 2: KG Persistence [depends_on: qbittorrent-agent]
**Agent**: `deployer-agent`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Add action is rejected | The magnet link or URL is malformed | Ask the user for a corrected link and call `qbittorrent_torrents` with `add_new_torrent` again. |
| Torrent does not appear in the list | The category or save path does not exist | Create or correct the category and repeat the add. |
| `graph_write` persistence is rejected | A node has no type or no link target | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |

## Output
- Qbittorrent Download Adder results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — User Interaction; Step 1 — Qbittorrent Agent
- **After level 0:** Step 2 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Add torrent/magnet downloads to qBittorrent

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
