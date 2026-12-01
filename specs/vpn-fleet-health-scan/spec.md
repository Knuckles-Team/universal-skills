# US-VPN-FLEET-HEALTH-SCAN — Scan VPN fleet health across all hosts

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/vpn-fleet-health-scan/`
Depends-on: discovery-agent, deployer-agent, verifier-agent (specialist agents with tools).
Code: `tests/test_vpn_fleet_health_scan.py`

## User Scenarios & Testing

### User Story 1 - Scan VPN health across fleet hosts (Priority: P1)

An infrastructure operator needs to scan the health of VPN connections across all fleet hosts: discover hosts, check VPN tunnel status, and report any disconnected or degraded tunnels.

**Acceptance Scainers**.

1. **Given** a fleet of hosts, **When** the operator loads vpn-fleet-health-scan, **Then** it discovers all hosts (tun_tm_hosts), checks VPN tunnel status on each host (tun_tm_system), aggregates results, and persists with graph_write as typed nodes and edges.

### User Story 2 - Enforce per-host VPN status reporting (Priority: P1)

Every host must report its VPN tunnel status (connected/disconnected/degraded).

**Acceptance Scenarios**.

1. **Given** a fleet scan, **When** the test reads the Steps, **Then** it finds explicit per-host VPN status reporting (connected/disconnected/degraded).

## Edge Cases

- Host unreachable: skip and note.
- VPN status query fails: retry once and note.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes four steps across three specialist agents. Rows: `US-VPN-FLEET-HEALTH-SCAN-R001`, `US-VPN-FLEET-HEALTH-SCAN-R001.1` to `.4`.
- **FR-002**: The workflow enforces per-host VPN status reporting. Rows: `US-VPN-FLEET-HEALTH-SCAN-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-VPN-FLEET-HEALTH-SCAN-R003`.

## Success Criteria

- **SC-001**: The workflow scans all hosts and reports VPN status. Rows: `US-VPN-FLEET-HEALTH-SCAN-R001.1` through `.4`.
- **SC-002**: Every host reports VPN status. Rows: `US-VPN-FLEET-HEALTH-SCAN-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- tunnel-manager-mcp and tun_tm_system are accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the vpn-fleet-health-scan workflow that scans VPN fleet health across all hosts.

## Scope and interfaces

In scope: the vpn-fleet-health-scan workflow skill and its four steps across three specialist agents.

Out of scope: the individual VPN connections, tunnel-manager-mcp, and the graph database.
