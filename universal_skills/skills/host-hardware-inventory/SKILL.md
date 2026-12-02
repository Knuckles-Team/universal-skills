---
name: host-hardware-inventory
skill_type: workflow
description: >-
  Collect hardware profile details (CPU, memory, disk, OS, GPU/accelerator) and
  current resource utilization across reachable hardware nodes. Use when a fleet
  operator needs a consolidated hardware and current-utilization inventory; this
  workflow is read-only.
domain: health-workflows
license: MIT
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
metadata:
  spec_digest: '088a0c53caa3db6fea5debfa3c2cdf8384854cb10538ea2858cabcc371c82800'
  version: '1.7.0'
  author: Knuckles-Team
---

# Host Hardware Inventory Workflow

Compose the named atomic skills without adding new discovery logic here.

## Inputs

Provide the target hardware node selection.

## Steps

1. Collect hardware details by invoking `$hardware-profile-sweep` for the target nodes. Verify that `hardware_profile` lists CPU, memory, disk, OS and GPU for each node.
2. Sample utilization by invoking `$host-resource-sampler` for the same nodes. Verify that `resource_sample` covers every node in `hardware_profile`.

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

<!-- spec:begin -->
## Goal

Consolidated hardware profile and utilization inventory

## Steps

1. Initialize academic-alpha-scanner
   - Run: `academic-alpha-scanner.setup`
   - Verify: All inputs available
2. Execute academic-alpha-scanner
   - Run: `academic-alpha-scanner.execute`
   - Verify: Output produced
3. Verify academic-alpha-scanner results
   - Run: `academic-alpha-scanner.verify`
   - Verify: Success criteria met
4. Complete step 1 of agent-browser
   - Run: `agent-browser.step_1`
   - Verify: Step 1 completes successfully
5. Complete step 2 of agent-browser
   - Run: `agent-browser.step_2`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- `graph_orchestrate`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
<!-- spec:end -->
