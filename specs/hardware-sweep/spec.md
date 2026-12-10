# US-HARDWARE-SWEEP — OS and hardware information sweep

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/hardware-sweep/`
Part: skills.library — Skill library
Depends-on: discovery-agent, deployer-agent, verifier-agent, dns-configurator (specialist agents with tools).
Code: `tests/test_hardware_sweep.py`

## User Scenarios & Testing

### User Story 1 - Collect hardware info for all inventory hosts (Priority: P1)

An infrastructure operator needs to sweep OS and hardware information across all inventory hosts: CPU, memory, disk, GPU, and OS details. Results are ingested into the KG for troubleshooting and service designation decisions.

**Acceptance Scenarios**:.

1. **Given** an inventory of hosts, ** When** the infrastructure-operator loads hardware-sweep, ** Then** it calls discovery-agent (list hosts), deployer-agent (collect CPU/memory/disk/OS), verifier-agent (detect GPUs via lspci/nvidia-smi), and persists with graph_write in DAG order, returning HardwareNode and GPUAccelerator nodes in the KG.

### User Story 2 - Enforce DAG execution (Priority: P1)

Steps 0-2 run in parallel (list hosts, collect hardware, detect accelerators); Step 3 (KG update) depends on all; Step 4 (persist) depends on Step 3.

**Acceptance Scenarios**:.

1. **Given** arbora reachable, ** When** the workflow runs, ** Then** it offloads to `graph_orchestrate action=execute_workflow`.

## Edge Cases

- Host unreachable during collection: skip and note.
- GPU detection fails on a host: record as absent.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps with specialist agents. Rows: `US-HARDWARE-SWEEP-R001`, `US-HARDWARE-SWEEP-R001.1` to `.5`.
- **FR-002**: The workflow declares parallel execution_mode and four specialist agents. Rows: `US-HARDWARE-SWEEP-R002`.
- **FR-003**: The workflow ingests hardware info into the KG. Rows: `US-HARDWARE-SWEEP-R003`.

## Success Criteria

- **SC-001**: The workflow collects CPU, memory, disk, GPU, and OS for every host. Rows: `US-HARDWARE-SWEEP-R001.1` through `.5`.
- **SC-002**: Hardware data is persisted to the KG. Rows: `US-HARDWARE-SWEEP-R003`.

## Assumptions

- The infrastructure-operator agent is available.
- tunnel-manager-mcp, systems-manager-mcp, and graph_write are accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the hardware-sweep workflow that collects OS and hardware information across inventory hosts.

## Scope and interfaces

In scope: the hardware-sweep workflow skill and its five steps across four specialist agents.

Out of scope: the individual MCP servers, lspci/nvidia-smi, and the graph database.
