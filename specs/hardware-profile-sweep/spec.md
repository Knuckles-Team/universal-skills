# US-HARDWARE-PROFILE-SWEEP — Collect CPU, memory, disk, GPU across nodes

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/hardware-profile-sweep/`
Part: skills.library — Skill library
Depends-on: systems-manager-mcp, tunnel-manager-mcp (tools).
Code: `tests/test_hardware_profile_sweep.py`

## User Scenarios & Testing

### User Story 1 - Collect hardware profiles across reachable nodes (Priority: P1)

An operator needs to collect CPU, memory, disk, OS info, and GPU/accelerator details across all reachable hardware nodes.

**Acceptance Scenarios**.

1. **Given** a list of hardware nodes, **When** the operator loads hardware-profile-sweep, **Then** it queries core system resources (systems-manager-mcp, returns OS/CPU/memory/disk for each host, sm_storage_health report lists drive health), detects accelerators (nvidia-smi or lspci, reports model/VRAM/driver or no accelerator), and formats against HardwareNode and GPUAccelerator ontology classes (every host has CPU cores, RAM size, OS populated).

## Edge Cases

- Host unreachable: skip and note.
- GPU detection fails: record no accelerator.
- Storage health query fails: retry with different parameters.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-HARDWARE-PROFILE-SWEEP-R001`, `US-HARDWARE-PROFILE-SWEEP-R001.1` to `.3`.
- **FR-002**: The workflow enforces ontology formatting (HardwareNode, GPUAccelerator). Rows: `US-HARDWARE-PROFILE-SWEEP-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-HARDWARE-PROFILE-SWEEP-R003`.

## Success Criteria

- **SC-001**: The workflow collects OS, CPU, memory, disk, and GPU for every reachable host. Rows: `US-HARDWARE-PROFILE-SWEEP-R001.1` through `.3`.
- **SC-002**: Every host object has CPU, RAM, and OS fields populated. Rows: `US-HARDWARE-PROFILE-SWEEP-R002`.

## Assumptions

- systems-manager-mcp and tunnel-manager-mcp are accessible.
- nvidia-smi or lspci is available on target hosts.

## Why a new spec

No spec owns the hardware-profile-sweep skill that collects CPU, memory, disk, GPU across hardware nodes.

## Scope and interfaces

In scope: the hardware-profile-sweep skill and its three steps.

Out of scope: the individual hardware nodes, the MCP servers, and the ontology definition.
