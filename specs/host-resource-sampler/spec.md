# US-HOST-RESOURCE-SAMPLER — Gather CPU, memory, disk, and load average across hosts

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SYSTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/host-resource-sampler/`
Part: skills.library — Skill library
Depends-on: systems-manager-mcp, tunnel-manager-mcp (tools).
Code: `tests/test_host_resource_sampler.py`

## User Scanners & Testing

### User Story 1 - Sample CPU, memory, disk, load across multiple remote hosts (Priority: P1)

An operator needs to gather CPU, memory, disk, and load average utilization metrics across multiple remote hosts via SSH: execute diagnostic sweeps, parse utilization outputs, and output standardized telemetry JSON with alerting.

**Acceptance Scenarios**.

1. **Given** a set of hosts, **When** the operator loads host-resource-sampler, ** Then** it coordinates concurrent telemetry sweeps (tunnel-manager-mcp run_command, dispatches top/loadavg/free/df/iostat across targets), parses raw output into CPU/load/memory/disk ratios (host_metrics with cpu_pct, load_avg, mem_pct, disk_pct per host), and compiles the telemetry report (flags hosts over CPU 90%, memory 92%, disk 88% with status SUCCESS and summary_markdown).

## Edge Cases

- Host unreachable: skip and note.
- Command execution fails: retry with different command.
- Parse fails: check output format and retry.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-HOST-RESOURCE-SAMPLER-R001`, `US-HOST-RESOURCE-SAMPLER-R001.1` to `.3`.
- **FR-002**: The workflow outputs standardized telemetry JSON. Rows: `US-HOST-RESOURCE-SAMPLER-R002`.
- **FR-003**: The workflow alerts on CPU 90%, memory 92%, disk 88%. Rows: `US-HOST-RESOURCE-SAMPLER-R003`.

## Success Criteria

- **SC-001**: The workflow dispatches, parses, and compiles reports. Rows: `US-HOST-RESOURCE-SAMPLER-R001.1` through `.3`.
- **SC-002**: Standardized telemetry JSON is output. Rows: `US-HOST-RESOURCE-SAMPLER-R002`.

## Assumptions

- tunnel-manager-mcp and systems-manager-mcp are accessible.

## Why a new spec

No spec owns the host-resource-sampler skill that gathers system resource metrics.

## Scope and interfaces

In scope: the host-resource-sampler skill and its three steps.

Out of scope: the individual hosts, the diagnostic commands, and the telemetry output format.
