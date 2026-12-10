# US-QBITTORRENT-DOWNLOADS-CHECKER — Check qBittorrent download status

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/qbittorrent-downloads-checker/`
Part: skills.library — Skill library
Depends-on: discovery-agent, deployer-agent, verifier-agent (specialist agents with tools).
Code: `tests/test_qbittorrent_downloads_checker.py`

## User Scenarios & Testing

### User Story 1 - Check qBittorrent download status (Priority: P1)

An infrastructure operator needs to check the current status of all qBittorrent downloads, categorizing them by state (downloading, seeding, completed, paused, error, etc.).

**Acceptance Scenarios**:.

1. **Given** a qBittorrent instance, ** When** the operator loads qbittorrent-downloads-checker, ** Then** it lists all torrents (qbittorrent_torrents get_torrent_list), categorizes them by state, and persists with graph_write.

### User Story 2 - Enforce status categorization (Priority: P1)

Every torrent must be categorized by its current state.

**Acceptance Scenarios**:.

1. **Given** the workflow text, ** When** the test reads the Steps, ** Then** it finds explicit state categorization (downloading, seeding, completed, paused, error, stopped).

## Edge Cases

- qBittorrent not running: report and exit.
- Network error listing torrents: retry once and report.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-QBITTORRENT-DOWNLOADS-CHECKER-R001`, `US-QBITTORRENT-DOWNLOADS-CHECKER-R001.1` to `.3`.
- **FR-002**: The workflow enforces state categorization. Rows: `US-QBITTORRENT-DOWNLOADS-CHECKER-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-QBITTORRENT-DOWNLOADS-CHECKER-R003`.

## Success Criteria

- **SC-001**: The workflow lists all torrents and categorizes them by state. Rows: `US-QBITTORRENT-DOWNLOADS-CHECKER-R001.1` through `.3`.
- **SC-002**: Every torrent has a state category. Rows: `US-QBITTORRENT-DOWNLOADS-CHECKER-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- qbittorrent-agent is accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the qbittorrent-downloads-checker workflow that checks qBittorrent download status.

## Scope and interfaces

In scope: the qbittorrent-downloads-checker workflow skill and its three steps across three specialist agents.

Out of scope: the qBittorrent daemon, the qbittorrent-agent, and the graph database.
