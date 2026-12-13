---
name: qbittorrent-download-adder
description: >-
  Prompts the user for a torrent/magnet download link and custom save parameters, then schedules and starts the download on qBittorrent.
metadata:
  version: '1.9.0'
  spec_digest: '62d5f24bb6c8c039bc65026af961a65544420218112847614e163095dbab4e61'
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
    tool_assignments:
      discovery-agent: [tun_tm_system, tun_tm_hosts]
      deployer-agent: [pt_stack, cnt_cm_compose_operations]
  tags: ['qbittorrent', 'torrents', 'adder', 'downloads', 'qbittorrent-agent']
  concept: CONCEPT:INFRA-001
---

# Qbittorrent Download Adder Workflow

**CONCEPT:INFRA-001**

Prompts the user for a torrent/magnet download link and custom save parameters, then schedules and starts the download on qBittorrent.

<!-- spec:begin -->
## Goal

Prompts the user for a torrent/magnet download link and custom save parameters, then schedules and starts the download on qBittorrent.

## Steps

1. Ask the user for the magnet link or torrent URL, save category and queue priority.
   - Run: `download_link`
   - Verify: `download_link` and `save_category` are provided and confirmed.
2. Add the torrent with `qbittorrent_torrents` using the `add_new_torrent` action.
   - Run: `qbittorrent_torrents`
   - Verify: `addition_result` reports success and that `get_torrent_list` shows the new torrent.
3. Persist the results as typed nodes and edges with `graph_write`.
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
| Step 1 fails | The check did not hold: `download_link` and `save_category` are provided and confirmed | Create or correct the category and repeat the add. |
| Step 2 fails | The check did not hold: `addition_result` reports success and that `get_torrent_list` shows the new torrent | Create or correct the category and repeat the add. |
| Step 3 fails | The check did not hold: A follow-up `graph_query` returns the new nodes linked to existing domain entities | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |
<!-- spec:end -->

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
