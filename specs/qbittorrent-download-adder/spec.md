# US-QBITTORRENT-DOWNLOAD-ADDER — Add torrent/magnet downloads to qBittorrent

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/qbittorrent-download-adder/`
Part: skills.library — Skill library
Depends-on: discovery-agent, deployer-agent (specialist agents with tools).
Code: `tests/test_qbittorrent_download_adder.py`

## User Scenarios & Testing

### User Story 1 - Add torrent/magnet downloads (Priority: P1)

An infrastructure operator needs to add a torrent/magnet download to qBittorrent with custom save parameters.

**Acceptance Scenarios**:.

1. **Given** a magnet link, ** When** the operator loads qbittorrent-download-adder, ** Then** it prompts the user for the magnet link/torrent URL, save category, and queue priority, adds the torrent (qbittorrent_torrents add_new_torrent), and persists with graph_write.

### User Story 2 - Enforce user input validation (Priority: P1)

The workflow must validate that download_link and save_category are provided and confirmed.

**Acceptance Scenarios**:.

1. **Given** the workflow text, ** When** the test reads Step 0, ** Then** it finds the explicit requirement for download_link and save_category confirmation.

## Edge Cases

- Invalid magnet link: prompt the user for a new link.
- Category not found: create a new category and retry.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-QBITTORRENT-DOWNLOAD-ADDER-R001`, `US-QBITTORRENT-DOWNLOAD-ADDER-R001.1` to `.3`.
- **FR-002**: The workflow enforces user input validation. Rows: `US-QBITTORRENT-DOWNLOAD-ADDER-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-QBITTORRENT-DOWNLOAD-ADDER-R003`.

## Success Criteria

- **SC-001**: The workflow adds a torrent and persists the result. Rows: `US-QBITTORRENT-DOWNLOAD-ADDER-R001.1` through `.3`.
- **SC-002**: User input (magnet link, save category) is validated. Rows: `US-QBITTORRENT-DOWNLOAD-ADDER-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- qbittorrent-agent is accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the qbittorrent-download-adder workflow that adds torrent/magnet downloads to qBittorrent.

## Scope and interfaces

In scope: the qbittorrent-download-adder workflow skill and its three steps across two specialist agents.

Out of scope: the qBittorrent daemon, the qbittorrent-agent, and the graph database.
