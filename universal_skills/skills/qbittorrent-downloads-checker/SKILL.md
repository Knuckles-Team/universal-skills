---
name: qbittorrent-downloads-checker
description: >-
  Connects to your qBittorrent server, lists active and completed torrents, and displays a comprehensive download progress dashboard.
metadata:
  version: '1.9.0'
  spec_digest: '8cf5a53558d77ca4389cb8f98b0f011af112e37ac664e48417ead5cd53292201'
  version: '1.9.0'
  skill_type: workflow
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
---

# Qbittorrent Downloads Checker Workflow

**CONCEPT:INFRA-001**

Connects to your qBittorrent server, lists active and completed torrents, and displays a comprehensive download progress dashboard.

<!-- spec:begin -->
## Goal

Connects to your qBittorrent server, lists active and completed torrents, and displays a comprehensive download progress dashboard.

## Steps

1. List active and completed torrents with `qbittorrent_torrents` using the `get_torrent_list` action.
   - Run: `qbittorrent_torrents`
   - Verify: `active_torrent_list` includes state and progress for every torrent.
2. Query host disk capacity metrics through the systems manager tools.
   - Run: `disk_space_metrics`
   - Verify: `disk_space_metrics` reports free space for the download volume.
3. Present the progress and disk headroom dashboard as `view_confirmation` to the user.
   - Run: `view_confirmation`
   - Verify: Completed items and any low-headroom warning are highlighted.
4. Persist the results as typed nodes and edges with `graph_write`.
   - Run: `graph_write`
   - Verify: A follow-up `graph_query` returns the new nodes linked to existing domain entities.

## Outputs

- A follow-up `graph_query` returns the new nodes linked to existing domain entities.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `active_torrent_list` includes state and progress for every torrent | Check connectivity and credentials with `qbittorrent_torrents`, then list again. |
| Step 2 fails | The check did not hold: `disk_space_metrics` reports free space for the download volume | Select the correct host in the systems manager and request the disk metrics again. |
| Step 3 fails | The check did not hold: Completed items and any low-headroom warning are highlighted | Stop, read the output of `view_confirmation`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: A follow-up `graph_query` returns the new nodes linked to existing domain entities | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |
<!-- spec:end -->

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
