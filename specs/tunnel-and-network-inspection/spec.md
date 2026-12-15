# US-TUNNEL-AND-NETWORK-INSPECTION — Audit SSH tunnels, network connectivity, and interface status

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/tunnel-and-network-audit/`
Depends-on: discovery-agent, deployer-agent, verifier-agent (specialist agents with tools).
Code: `tests/test_tunnel_and_network_audit.py`

## User Scanners & Testing

### User Story 1 - Audit SSH tunnels, network connectivity, and network interfaces (Priority: P1)

An infrastructure operator needs to audit active SSH tunnels and network connectivity alongside system network interface status: discovery, deployment verification, and network status checks.

**Acceptance Scanners**.

1. **Given** a network to audit, ** When** the operator loads tunnel-and-network-audit, ** Then** it audits SSH tunnels (discovery-agent with tun_tm_system/tun_tm_hosts), checks network connectivity (deployer-agent with pt_stack/cnt_cm_compose_operations), verifies network interface status (verifier-agent with pt_docker/cnt_cm_container_operations), and reports findings.

## Edge Cases

- SSH tunnel not found: check tunnel manager and retry.
- Network connectivity fails: check interface and retry.
- Interface status check fails: retry with different command.

## Requirements

- **FR-001**: The workflow invokes three audit groups: discovery, deployment, verification. Rows: `US-TUNNEL-AND-NETWORK-INSPECTION-R001`, `US-TUNNEL-AND-NETWORK-INSPECTION-R001.1` to `.3`.
- **FR-002**: The workflow enforces parallel specialist agent execution. Rows: `US-TUNNEL-AND-NETWORK-INSPECTION-R002`.
- **FR-003**: The workflow audits SSH tunnels and network interfaces. Rows: `US-TUNNEL-AND-NETWORK-INSPECTION-R003`.

## Success Criteria

- **SC-001**: The workflow audits tunnels, connectivity, and interfaces. Rows: `US-TUNNEL-AND-NETWORK-INSPECTION-R001.1` through `.3`.
- **SC-002**: Parallel specialist agent execution is enforced. Rows: `US-TUNNEL-AND-NETWORK-INSPECTION-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- Tunnel-manager and container-manager MCPs are accessible.

## Why a new spec

No spec owns the tunnel-and-network-audit skill that audits SSH tunnels and network connectivity.

## Scope and interfaces

In scope: the tunnel-and-network-audit skill and its three audit groups.

Out of scope: the individual SSH tunnels, the network interfaces, and the tunnel-manager MCP.
