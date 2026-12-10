# US-HOST-PROCESS-INSPECTOR — Read-only host process inspector for slow/hot machines

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SYSTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/host-process-inspector/`
Part: skills.library — Skill library
Depends-on: tunnel-manager-mcp, systems-manager-mcp (tools).
Code: `tests/test_host_process_inspector.py`

## User Scanners & Testing

### User Story 1 - Rank CPU/RAM offenders, find zombies, detect swap exhaustion (Priority: P1)

An operator needs a read-only host process inspector: rank worst CPU/RAM offenders, find zombie/defunct processes and their parent, flag orphaned-to-PID1 runaways, detect swap exhaustion, list D-state processes, map culprit PIDs to tmux sessions, and produce a ranked hog report with kill/reap candidates.

**Acceptance Scenarios**.

1. **Given** a host under pressure, **When** the operator loads host-process-inspector, ** Then** it runs read-only process inspection via tunnel-manager-mcp (ps/free/proc reads), ranks the worst CPU/RAM offenders (full cmdline, not just comm), finds zombie/defunct processes and names their non-reaping parent, flags orphaned-to-PID1 runaways, detects swap exhaustion and top swap holders, lists D-state processes, and maps PIDs to tmux sessions.

## Edge Cases

- SSH connection fails: retry with different host alias.
- Process not found: check PID recycling and re-read.
- tmux session mapping fails: note and continue.

## Requirements

- **FR-001**: The workflow invokes one read-only step with six inspection categories. Rows: `US-HOST-PROCESS-INSPECTOR-R001`, `US-HOST-PROCESS-INSPECTOR-R001.1` to `.6`.
- **FR-002**: The workflow enforces read-only: never kills, reaps, or tunes. Rows: `US-HOST-PROCESS-INSPECTOR-R002`.
- **FR-003**: The workflow judges load against cores (load/nproc). Rows: `US-HOST-PROCESS-INSPECTOR-R003`.

## Success Criteria

- **SC-001**: The workflow ranks offenders, finds zombies, detects swap exhaustion, and maps PIDs. Rows: `US-HOST-PROCESS-INSPECTOR-R001.1` through `.6`.
- **SC-002**: Read-only enforcement: no kill/reap/tune actions. Rows: `US-HOST-PROCESS-INSPECTOR-R002`.

## Assumptions

- tunnel-manager-mcp and systems-manager-mcp are accessible.

## Why a new spec

No spec owns the host-process-inspector skill that performs read-only host process inspection.

## Scope and interfaces

In scope: the host-process-inspector skill and its six inspection categories.

Out of scope: the individual processes, the tunnel-manager-mcp server, and the systems-manager-mcp server.
