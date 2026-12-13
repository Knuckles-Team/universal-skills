---
name: host-hardware-inventory
description: >-
  Collect hardware profile details (CPU, memory, disk, OS, GPU/accelerator) and
  current resource utilization across reachable hardware nodes. Use when a fleet
  operator needs a consolidated hardware and current-utilization inventory; this
  workflow is read-only.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'ce6bc90422848fa4b39fc92c4b3d6643949157faaad536df898b635cfbf3a728'
  version: '1.9.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: health-workflows
  requires: []
  agent: infra-health-orchestrator
  team_config:
    name: host-hardware-inventory-team
    task_pattern: fleet hardware profile and utilization inventory
    execution_mode: sequential
    specialist_ids:
      - hardware-profile-sweep
      - host-resource-sampler
  tags: [health, infrastructure, hardware, inventory]
  concept: CONCEPT:HEALTH-001
---

# Host Hardware Inventory Workflow

Compose the named atomic skills without adding new discovery logic here.

## Inputs

Provide the target hardware node selection.

<!-- spec:begin -->
## Goal

Collect hardware profile details (CPU, memory, disk, OS, GPU/accelerator) and current resource utilization across reachable hardware nodes.

## Steps

1. Collect hardware details by invoking `$hardware-profile-sweep` for the target nodes.
   - Run: `$hardware-profile-sweep`
   - Verify: `hardware_profile` lists CPU, memory, disk, OS and GPU for each node.
2. Sample utilization by invoking `$host-resource-sampler` for the same nodes.
   - Run: `$host-resource-sampler`
   - Verify: `resource_sample` covers every node in `hardware_profile`.

## Outputs

- `resource_sample` covers every node in `hardware_profile`.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `hardware_profile` lists CPU, memory, disk, OS and GPU for each node | Check connectivity to the node and rerun `$hardware-profile-sweep` for it. |
| Step 2 fails | The check did not hold: `resource_sample` covers every node in `hardware_profile` | Pass the node list from `hardware_profile` into `$host-resource-sampler` and rerun. |
<!-- spec:end -->

### Step 0: hardware-profile-sweep [skill: hardware-profile-sweep]

Invoke `$hardware-profile-sweep` with the workflow inputs to collect
CPU, memory, disk, OS, and GPU/accelerator details across the nodes.

Expected: `hardware_profile`

### Step 1: host-resource-sampler [skill: host-resource-sampler] [depends_on: Step 0]

Invoke `$host-resource-sampler` with `hardware_profile`'s node
selection to sample current utilization for the same nodes.

Expected: `resource_sample`

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Node absent from `hardware_profile` | Node unreachable | Check connectivity to the node and rerun `$hardware-profile-sweep` for it. |
| `resource_sample` covers different nodes | Node selection not passed through | Pass the node list from `hardware_profile` into `$host-resource-sampler` and rerun. |
| Inventory lacks utilization | Sampler skipped | Invoke `$host-resource-sampler` and attach its output. |

## Output

Return `hardware_profile` and `resource_sample` as the consolidated inventory.

## Execution

- **Run first:** Step 0 — `$hardware-profile-sweep`.
- **After level 0:** Step 1 — `$host-resource-sampler`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
