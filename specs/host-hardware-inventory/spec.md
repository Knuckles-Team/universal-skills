# US-HOST-HARDWARE-INVENTORY — Consolidated hardware profile and utilization inventory

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `HEALTH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/host-hardware-inventory/`
Part: skills.library — Skill library
Depends-on: hardware-profile-sweep, host-resource-sampler (atomic skills).
Code: `tests/test_host_hardware_inventory.py`

## User Scanners & Testing

### User Story 1 - Collect hardware profile and resource utilization across nodes (Priority: P1)

An infra-health-orchestrator needs to collect hardware profile details (CPU, memory, disk, OS, GPU/accelerator) and current resource utilization across reachable hardware nodes. This workflow is read-only.

**Acceptance Scanners**.

1. **Given** target hardware nodes, ** When** the orchestrator loads host-hardware-inventory, ** Then** it collects hardware details (hardware-profile-sweep, hardware_profile lists CPU/memory/disk/OS/GPU for each node), and samples utilization (host-resource-sampler, resource_sample covers every node in hardware_profile).

## Edge Cases

- Hardware profile fails: skip and note.
- Resource sampling fails: retry with different host alias.
- No nodes selected: ask user for valid nodes.

## Requirements

- **FR-001**: The workflow invokes two steps across two atomic skills in sequential mode. Rows: `US-HOST-HARDWARE-INVENTORY-R001`, `US-HOST-HARDWARE-INVENTORY-R001.1` to `.2`.
- **FR-002**: The workflow enforces resource_sample covers every node in hardware_profile. Rows: `US-HOST-HARDWARE-INVENTORY-R002`.
- **FR-003**: The workflow is read-only. Rows: `US-HOST-HARDWARE-INVENTORY-R003`.

## Success Criteria

- **SC-001**: The workflow collects hardware profile and resource sampling. Rows: `US-HOST-HARDWARE-INVENTORY-R001.1` through `.2`.
- **SC-002**: resource_sample covers every node in hardware_profile. Rows: `US-HOST-HARDWARE-INVENTORY-R002`.

## Assumptions

- The infra-health-orchestrator agent is available.
- hardware-profile-sweep and host-resource-sampler are accessible.

## Why a new spec

No spec owns the host-hardware-inventory skill that collects hardware profile and utilization.

## Scope and interfaces

In scope: the host-hardware-inventory skill and its two steps across two atomic skills.

Out of scope: the individual nodes, the hardware-profile-sweep skill, and the host-resource-sampler skill.
