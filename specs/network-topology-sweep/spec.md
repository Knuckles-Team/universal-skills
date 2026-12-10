# US-NETWORK-TOPOLOGY-SWEEP — Discover subnets, VLANs, interfaces, connectivity

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/network-topology-sweep/`
Part: skills.library — Skill library
Depends-on: tunnel-manager-mcp, systems-manager-mcp (tools).
Code: `tests/test_network_topology_sweep.py`

## User Scenarios & Testing

### User Story 1 - Discover network topology across all nodes (Priority: P1)

An operator needs to discover active subnets, VLANs, network interfaces, and connectivity states across all registered hardware nodes.

**Acceptance Scenarios**.

1. **Given** a list of hardware nodes, **When** the operator loads network-topology-sweep, **Then** it reads the host inventory from inventory.yaml (tunnel-manager-mcp, non-empty host list), probes reachability with BatchMode SSH (marks each host reachable or unreachable), scans interfaces with ip addr show and ip route (each host has at least one interface with an address), and exports topology as JSON with NetworkSubnet, NetworkInterface, and VPNTunnel entries (json.tool parses successfully).

## Edge Cases

- Host unreachable: skip and note.
- No interfaces found: retry with different command.
- JSON export fails: check data format and retry.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-NETWORK-TOPOLOGY-SWEEP-R001`, `US-NETWORK-TOPOLOGY-SWEEP-R001.1` to `.4`.
- **FR-002**: The workflow enforces per-host reachability probing. Rows: `US-NETWORK-TOPOLOGY-SWEEP-R002`.
- **FR-003**: The workflow exports JSON topology. Rows: `US-NETWORK-TOPOLOGY-SWEEP-R003`.

## Success Criteria

- **SC-001**: The workflow discovers inventory, probes, scans, and exports. Rows: `US-NETWORK-TOPOLOGY-SWEEP-R001.1` through `.4`.
- **SC-002**: Every host is marked reachable or unreachable. Rows: `US-NETWORK-TOPOLOGY-SWEEP-R002`.

## Assumptions

- tunnel-manager-mcp and systems-manager-mcp are accessible.
- inventory.yaml exists with valid host definitions.

## Why a new spec

No spec owns the network-topology-sweep skill that discovers subnets, VLANs, interfaces, and connectivity.

## Scope and interfaces

In scope: the network-topology-sweep skill and its four steps.

Out of scope: the individual network nodes, the MCP servers, and the inventory.yaml file.
