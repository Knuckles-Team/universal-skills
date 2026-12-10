# US-HOST-DISK-RECLAIMER — Discover disk usage and safely reclaim space

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SYSTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/host-disk-reclaimer/`
Part: skills.library — Skill library
Depends-on: discover_disk.sh, cleanup scripts (scripts/), df, du, tunnel-manager-mcp, container-manager-mcp.
Code: `tests/test_host_disk_reclaimer.py`

## User Scanners & Testing

### User Story 1 - Discover disk consumers and safely reclaim space (Priority: P1)

An operator needs to find what consumes disk on a host and safely reclaim space: read-only df/du discovery, then gated cleanup of caches, merged git worktrees, registry GC, docker prune, and duplicate venvs. Runs read-only discovery first, then gated reclamation in safety order.

**Acceptance Scenarios**.

1. **Given** a host with disk pressure, **When** the operator loads host-disk-reclaimer, ** Then** it runs read-only discovery (scripts/discover_disk.sh, reports fullest filesystem, top-level du breakdown, package caches, git worktree count/size, .venv dirs, Docker registry), identifies the dominant category, reclaims regenerable things only (caches, merged worktrees, orphaned registry blobs, duplicate venvs), and measures each step (df -h before/after, reports reclaimed space).

## Edge Cases

- Disk space insufficient for dry-run: proceed with caution.
- Cleanup script fails: check permissions and retry.
- Docker registry GC fails: retry with different flags.

## Requirements

- **FR-001**: The workflow invokes two phases: discover (read-only) then reclaim. Rows: `US-HOST-DISK-RECLAIMER-R001`, `US-HOST-DISK-RECLAIMER-R001.1` to `.2`.
- **FR-002**: The workflow enforces read-only discovery before any deletion. Rows: `US-HOST-DISK-RECLAIMER-R002`.
- **FR-003**: The workflow only reclaims regenerable things. Rows: `US-HOST-DISK-RECLAIMER-R003`.

## Success Criteria

- **SC-001**: The workflow discovers, identifies dominant category, and reclaims. Rows: `US-HOST-DISK-RECLAIMER-R001.1` through `.2`.
- **SC-002**: Read-only discovery runs before any deletion. Rows: `US-HOST-DISK-RECLAIMER-R002`.

## Assumptions

- discover_disk.sh and cleanup scripts are in scripts/.
- df and du are available on the host.

## Why a new spec

No spec owns the host-disk-reclaimer skill that discovers disk usage and safely reclaims space.

## Scope and interfaces

In scope: the host-disk-reclaimer skill and its two phases.

Out of scope: the individual disk consumers, the cleanup scripts, and the host filesystem.
