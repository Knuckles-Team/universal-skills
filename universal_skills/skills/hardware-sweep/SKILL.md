---
name: hardware-sweep
description: >-
  OS and hardware information sweep across all inventory hosts. Collects CPU, memory, disk, GPU, and OS details for each machine and ingests them into the Knowledge Graph for troubleshooting and service designation decisions.
metadata:
  version: '1.9.0'
  spec_digest: '47a87e042649557e78446fe3019ca2a800d3bbb09814225c5349266d0b197e86'
  version: '1.9.0'
  skill_type: workflow
  domain: infrastructure-workflows
  agent: infrastructure_operator
  team_config:
    name: infrastructure_ops_team
    task_pattern: infrastructure deployment and operations
    execution_mode: parallel
    specialist_ids:
      - discovery-agent
      - deployer-agent
      - verifier-agent
      - dns-configurator
    tool_assignments:
      discovery-agent: [tun_tm_system, tun_tm_hosts]
      deployer-agent: [pt_stack, cnt_cm_compose_operations]
      verifier-agent: [pt_docker, cnt_cm_container_operations]
      dns-configurator: [adg_rewrites, td_zones]
  tags: ['hardware', 'sweep', 'discovery', 'os', 'system-info']
  concept: CONCEPT:INFRA-001
---

# Hardware Sweep Workflow

**CONCEPT:INFRA-001**

OS and hardware information sweep across all inventory hosts. Collects CPU, memory, disk, GPU, and OS details for each machine and ingests them into the Knowledge Graph for troubleshooting and service designation decisions.

<!-- spec:begin -->
## Goal

OS and hardware information sweep across all inventory hosts.

## Steps

1. List inventory hosts with the `discovery-agent` using `tun_tm_hosts`.
   - Run: `discovery-agent`
   - Verify: The host list shows a connectivity status for each host.
2. Collect CPU, memory, disk and OS details from every reachable host.
   - Run: `cpu`
   - Verify: `cpu`, `memory`, `disk` and `os` values are returned for each.
3. Detect accelerators with `lspci` or `nvidia-smi` on every reachable host.
   - Run: `lspci`
   - Verify: `gpu` and `driver` values are returned or recorded as absent.
4. Update the Knowledge Graph with `HardwareNode` and `GPUAccelerator` nodes linked by `HAS_ACCELERATOR`.
   - Run: `HardwareNode`
   - Verify: `graph_query` returns the updated nodes.
5. Persist the run with `graph_write`.
   - Run: `graph_write`
   - Verify: The typed result nodes are returned by `graph_query`.

## Outputs

- The typed result nodes are returned by `graph_query`.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The host list shows a connectivity status for each host | Stop, read the output of `discovery-agent`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: `cpu`, `memory`, `disk` and `os` values are returned for each | Stop, read the output of `cpu`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: `gpu` and `driver` values are returned or recorded as absent | Stop, read the output of `lspci`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `graph_query` returns the updated nodes | Read the write error and correct the node identifier before writing again. |
| Step 5 fails | The check did not hold: The typed result nodes are returned by `graph_query` | Read the write error and correct the node identifier before writing again. |
<!-- spec:end -->

### Step 0: Tunnel Manager Mcp
**Agent**: `discovery-agent`
**Tools**: `tun_tm_system, tun_tm_hosts`

List all hosts from inventory with their connectivity status
Expected: `host, inventory`

### Step 1: collect-host-hardware [skill: systems-manager-mcp]
**Agent**: `deployer-agent`
**Tools**: `pt_stack, cnt_cm_compose_operations`

For each reachable host, collect CPU model and core count, total and available RAM, disk partitions and usage, OS distribution and kernel version
Expected: `cpu, memory, disk, os`

### Step 2: collect-accelerators [skill: systems-manager-mcp]
**Agent**: `verifier-agent`
**Tools**: `pt_docker, cnt_cm_container_operations`

For each reachable host, detect GPU/accelerator hardware via lspci or nvidia-smi and collect driver versions
Expected: `gpu, accelerator, driver`

### Step 3: Arbora
**Agent**: `dns-configurator`
**Tools**: `adg_rewrites, td_zones`

Update HardwareNode entries in the KG with collected hardware metadata and create GPUAccelerator nodes with HAS_ACCELERATOR relationships
Expected: `update, hardware, gpu`

### Step 4: KG Persistence [depends_on: arbora]
**Agent**: `dns-configurator`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Host shown unreachable | Tunnel or SSH problem | Check the host with `tun_tm_system` and rerun for that host after fixing connectivity. |
| GPU details missing | Driver tools not installed | Record the host as having no accelerator, or install `pciutils` and rerun the detection. |
| Node not updated in the graph | `graph_write` failed or the node key mismatched | Read the write error and correct the node identifier before writing again. |

## Output
- Hardware Sweep results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — Tunnel Manager Mcp; Step 1 — collect-host-hardware; Step 2 — collect-accelerators; Step 3 — Arbora
- **After level 0:** Step 4 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
