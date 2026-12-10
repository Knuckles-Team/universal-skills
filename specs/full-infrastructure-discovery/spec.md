# US-FULL-INFRASTRUCTURE-DISCOVERY — Infrastructure topology discovery pipeline

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/full-infrastructure-discovery/`
Part: skills.library — Skill library
Depends-on: tunnel-manager-mcp, container-manager-mcp, portainer-mcp, technitium-dns-mcp, arbora.
Code: `tests/test_full_infrastructure_discovery.py`

## User Scenarios & Testing

### User Story 1 - Discover infrastructure topology (Priority: P1)

An operator needs a governed fleet topology refresh. The workflow scans hosts, discovers containers, maps networking and DNS, and ingests a privacy-safe topology snapshot into the KG.

**Acceptance Scenarios**:.

1. **Given** an AgentConfig-managed inventory, ** When** the operator runs full-infrastructure-discovery, ** Then** it lists hosts (tunnel-manager-mcp), containers (container-manager-mcp), Portainer environments/stacks (portainer-mcp), scans networks (tunnel-manager-mcp), lists DNS records (technitium-dns-mcp), and ingests the snapshot through arbora as HardwareNode, Container, ContainerStack, NetworkSubnet, DNSRecord nodes.

### User Story 2 - Enforce privacy-safe topology (Priority: P1)

The workflow must not expose sensitive infrastructure details in its output — only the topology structure.

**Acceptance Scenarios**:.

1. **Given** the discovery output, ** When** the test reads the output section, ** Then** it finds only structural data (node counts, relationship types) without hostnames, addresses, or credentials.

## Edge Cases

- Host unreachable: skip and note in report.
- Container scan fails on a host: note the failure and continue.
- DNS scan returns no records: note and continue.

## Requirements

- **FR-001**: The workflow invokes six steps. Rows: `US-FULL-INFRASTRUCTURE-DISCOVERY-R001`, `US-FULL-INFRASTRUCTURE-DISCOVERY-R001.1` to `.6`.
- **FR-002**: The workflow enforces privacy-safe topology. Rows: `US-FULL-INFRASTRUCTURE-DISCOVERY-R002`.
- **FR-003**: The workflow ingests the snapshot through arbora. Rows: `US-FULL-INFRASTRUCTURE-DISCOVERY-R003`.

## Success Criteria

- **SC-001**: The workflow discovers all infrastructure layers. Rows: `US-FULL-INFRASTRUCTURE-DISCOVERY-R001.1` through `.6`.
- **SC-002**: No sensitive infrastructure details are exposed. Rows: `US-FULL-INFRASTRUCTURE-DISCOVERY-R002`.

## Assumptions

- AgentConfig-managed inventory is available.
- tunnel-manager-mcp, container-manager-mcp, portainer-mcp, technitium-dns-mcp are available.
- arbora is available for KG ingestion.

## Why a new spec

No spec owns the full-infrastructure-discovery workflow that discovers infrastructure topology.

## Scope and interfaces

In scope: the full-infrastructure-discovery workflow skill and its six steps.

Out of scope: the individual MCP servers, the AgentConfig system, and the graph database.
