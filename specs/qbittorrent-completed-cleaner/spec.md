# US-QBITTORRENT-COMPLETEd-CLEANER — Prune completed torrents

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/qbittorrent-completed-cleaner/`
Part: skills.library — Skill library
Depends-on: discovery-agent, deployer-agent, verifier-agent (specialist agents with tools).
Code: `tests/test_qbittorrent_completed_cleaner.py`

## User Scenarios & Testing

### User Story 1 - Prune completed torrents (Priority: P1)

An infrastructure operator needs to discover completed downloads, select torrents to remove, and securely prune the active dashboard list (optionally deleting files).

**Acceptance Scenarios**:.

1. **Given** a qBittorrent instance, ** When** the operator loads qbittorrent-completed-cleaner, ** Then** it lists completed torrents (qbittorrent_torrents get_torrent_list), shows them to the user for selection, removes selected torrents (delete_torrents), and persists with graph_write.

### User Story 2 - Enforce user selection (Priority: P1)

The workflow must prompt the user to confirm which torrents to delete and whether to erase data files.

**Acceptance Scenarios**:.

1. **Given** completed torrents, ** When** the workflow reaches Step 1, ** Then** it presents the list to the user and records selected_hashes and delete_files_flag after confirmation.

## Edge Cases

- No completed torrents: report and exit.
- User confirms no deletions: complete without action.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-QBITTORRENT-COMPLETED-CLEANER-R001`, `US-QBITTORRENT-COMPLETED-CLEANER-R001.1` to `.4`.
- **FR-002**: The workflow enforces user selection before deletion. Rows: `US-QBITTORRENT-COMPLETED-CLEANER-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-QBITTORRENT-COMPLETED-CLEANER-R003`.

## Success Criteria

- **SC-001**: The workflow lists, selects, removes, and persists. Rows: `US-QBITTORRENT-COMPLETED-CLEANER-R001.1` through `.4`.
- **SC-002**: User selection is confirmed before any deletion. Rows: `US-QBITTORRENT-COMPLETED-CLEANER-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- qbittorrent-agent is accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the qbittorrent-completed-cleaner workflow that prunes completed torrents.

## Scope and interfaces

In scope: the qbittorrent-completed-cleaner workflow skill and its four steps across three specialist agents.

Out of scope: the qBittorrent daemon, the qbittorrent-agent, and the graph database.
