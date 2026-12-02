---
name: qbittorrent-downloads-checker
skill_type: workflow
description: >-
  Connects to your qBittorrent server, lists active and completed torrents, and displays a comprehensive download progress dashboard.
domain: infrastructure-workflows
agent: infrastructure_operator
team_config:
  name: infrastructure_ops_team
  task_pattern: infrastructure deployment and operations
  execution_mode: parallel
  specialist_ids:
    - discovery-agent
    - deployer-agent
    - verifier-agent
  tool_assignments:
    discovery-agent: [tun_tm_system, tun_tm_hosts]
    deployer-agent: [pt_stack, cnt_cm_compose_operations]
    verifier-agent: [pt_docker, cnt_cm_container_operations]
tags: ['qbittorrent', 'torrents', 'downloads', 'media', 'qbittorrent-agent']
concept: CONCEPT:INFRA-001
metadata:
  spec_digest: 'a9a4cf7d361a466f0ba78e3d6324214f2dfa70f41c612f732611de277dc4c1c0'
  version: '1.7.0'
---

# Qbittorrent Downloads Checker Workflow

**CONCEPT:INFRA-001**

Connects to your qBittorrent server, lists active and completed torrents, and displays a comprehensive download progress dashboard.

## Steps

1. List active and completed torrents with `qbittorrent_torrents` using the `get_torrent_list` action. Verify that `active_torrent_list` includes state and progress for every torrent.
2. Query host disk capacity metrics through the systems manager tools. Verify that `disk_space_metrics` reports free space for the download volume.
3. Present the progress and disk headroom dashboard as `view_confirmation` to the user. Verify that completed items and any low-headroom warning are highlighted.
4. Persist the results as typed nodes and edges with `graph_write`. Verify that a follow-up `graph_query` returns the new nodes linked to existing domain entities.

### Step 0: Qbittorrent Agent
**Agent**: `discovery-agent`
**Tools**: `tun_tm_system, tun_tm_hosts`

Fetch all active and completed torrents, state information, and progress rates using qbittorrent_torrents with the get_torrent_list action.
Expected: `active_torrent_list`

### Step 1: Systems Manager
**Agent**: `deployer-agent`
**Tools**: `pt_stack, cnt_cm_compose_operations`

Query the available host disk capacity metrics to verify storage headroom for active downloads.
Expected: `disk_space_metrics`

### Step 2: User Interaction
**Agent**: `verifier-agent`
**Tools**: `pt_docker, cnt_cm_container_operations`

Present a comprehensive downloading status and disk capacity report, highlighting completed items and active disk headroom warnings.
Expected: `view_confirmation`

### Step 3: KG Persistence [depends_on: user-interaction]
**Agent**: `verifier-agent`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Torrent list fails to load | The qBittorrent endpoint is unreachable | Check connectivity and credentials with `qbittorrent_torrents`, then list again. |
| Disk metrics are missing | The systems manager has no entry for the download host | Select the correct host in the systems manager and request the disk metrics again. |
| `graph_write` persistence is rejected | A node has no type or no link target | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |
| `graph_orchestrate` cannot run the DAG | arbora is unreachable | Skip the offload and execute the steps natively in dependency order as described under `## Execution`. |

## Output
- Qbittorrent Downloads Checker results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — Qbittorrent Agent; Step 1 — Systems Manager; Step 2 — User Interaction
- **After level 0:** Step 3 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Check qBittorrent download status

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
