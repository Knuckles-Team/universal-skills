# US-CAPABILITY-DISCOVERY — Probe available capabilities across MCP servers

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SYS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/capability-discovery/`
Part: skills.library — Skill library
Depends-on: scanner-agent, analyzer-agent, remediator-agent (specialist agents with tools).
Code: `tests/test_capability_discovery.py`

## User Scanners & Testing

### User Story 1 - Probe MCP servers and build capability maps (Priority: P1)

A systems engineer needs a discovery workflow that probes available capabilities across MCP servers. Tests tool introspection, not execution — useful for building capability maps.

**Acceptance Scanners**.

1. **Given** a set of MCP servers, ** When** the engineer loads capability-discovery, ** Then** it probes tool introspection (scanner-agent with tun_tm_system/tun_tm_remote), analyzes capabilities (analyzer-agent with graph_analyze/tun_tm_security), and reports the capability map (remediator-agent with tun_tm_remote/tun_tm_inventory).

## User Scanners & Testing

### Requirements

- Tool introspection only — no execution.
- Capability map is produced for all probed servers.

### Edge Cases

- MCP server unreachable: skip and note.
- Tool introspection fails: retry with different params.

## Requirements

- **FR-001**: The workflow enforces tool introspection only — no execution. Rows: `US-CAPABILITY-DISCOVERY-R001`, `US-CAPABILITY-DISCOVERY-R001.1` to `.1`.
- **FR-002**: The workflow enforces parallel specialist agent execution. Rows: `US-CAPABILITY-DISCOVERY-R002`.
- **FR-003**: The workflow produces a capability map. Rows: `US-CAPABILITY-DISCOVERY-R003`.

## Success Criteria

- **SC-001**: The workflow probes, analyzes, and maps capabilities. Rows: `US-CAPABILITY-DISCOVERY-R001.1` through `.1`.
- **SC-002**: Tool introspection only — no execution. Rows: `US-CAPABILITY-DISCOVERY-R001`.

## Assumptions

- The systems-engineer agent is available.
- Tunnel-manager MCP is accessible.

## Why a new spec

No spec owns the capability-discovery skill that probes available capabilities across MCP servers.

## Scope and interfaces

In scope: the capability-discovery skill and its probe/analyze/map steps.

Out of scope: the individual MCP servers, the tool introspection results, and the capability map.
