---
name: k8s-node-rolling-update
description: >-
  Roll operating-system updates across a Kubernetes cluster one node at a time: discover healthy targets, process workers before control-plane nodes, cordon, drain, patch through an AgentConfig-resolved remote connection, reboot only when required, verify readiness, and uncordon. Use for governed node OS or kernel maintenance where workload availability must be preserved.
metadata:
  version: '1.9.0'
  spec_digest: '88b155feca6d7bce8266157c5cbe807499bb8623e87d4bf6f6c52b90611bef5b'
  version: '1.9.0'
  skill_type: workflow
  domain: infrastructure-workflows
  agent: infrastructure_operator
  team_config:
    name: infrastructure_ops_team
    task_pattern: rolling OS maintenance across a live Kubernetes cluster, one node at a time
    execution_mode: sequential
    specialist_ids:
      - systems-manager
      - devops-engineer
    tool_assignments:
      systems-manager: [tun_tm_remote]
      devops-engineer: [cnt_cm_k8s_cluster, graph_write]
  tags: [infra, kubernetes, rolling-update, patching, drain, cordon, node-maintenance]
  concept: CONCEPT:INFRA-001
---

# Kubernetes node rolling update

Scope: Roll operating-system updates across a Kubernetes cluster one node at a time: discover healthy targets, process workers before control-plane nodes, cordon, drain, patch through an AgentConfig-resolved remote connection, reboot only when required, verify readiness, and uncordon. Use for governed node OS or kernel maintenance where workload availability must be preserved. Do not use for application rollouts, initial cluster bootstrap, or uncoordinated fleet-wide patching.

**CONCEPT:INFRA-001**

Run a fail-fast, one-node-at-a-time OS-maintenance sequence while Kubernetes
keeps workloads available on the remaining nodes. Discover node identity and
roles from the live cluster. Resolve Kubernetes and remote-execution connection
references through AgentConfig at runtime; never place hostnames, addresses,
usernames, credentials, kubeconfig locations, or cluster-specific exceptions in
this skill or its retained output.

## Runtime inputs

Require the deployment to supply these named AgentConfig references:

- a Kubernetes connection reference with permission to inspect, cordon, drain,
  wait for, and uncordon nodes;
- a remote-execution profile reference that maps each discovered node identity
  to an authorized transport and privilege policy;
- an approved patch command profile and service-health command profile;
- optional node-selection and exclusion policy references.

Reject unresolved references. Accept connection names only in workflow inputs;
endpoints and credentials remain inside the configured providers. Determine
worker and control-plane ordering from standard Kubernetes node labels, with all
control-plane nodes last. Apply deployment-owned exclusions before starting.

<!-- spec:begin -->
## Goal

Roll operating-system updates across a Kubernetes cluster one node at a time: discover healthy targets, process workers before control-plane nodes, cordon, drain, patch through an AgentConfig-resolved remote connection, reboot only when required, verify readiness, and uncordon.

## Steps

1. Discover targets with `cnt_cm_k8s_cluster.list_nodes`.
   - Run: `cnt_cm_k8s_cluster.list_nodes`
   - Verify: `ordered_targets` lists workers first and control-plane nodes last, and that each is `Ready`.
2. Cordon the current node with `cnt_cm_k8s_cluster.cordon_node` after explicit approval.
   - Run: `cnt_cm_k8s_cluster.cordon_node`
   - Verify: `cordoned` is returned and the node shows unschedulable.
3. Drain the node with `cnt_cm_k8s_cluster.drain_node`.
   - Run: `cnt_cm_k8s_cluster.drain_node`
   - Verify: `drained` is returned and that no non-DaemonSet pods remain on it.
4. Patch the node with `tun_tm_remote.execute` using the approved patch profile.
   - Run: `tun_tm_remote.execute`
   - Verify: `patch_status` reports success and `patch_profile_digest` is returned.
5. Check reboot need with `tun_tm_remote.execute`, and reboot only if `reboot_required` is true.
   - Run: `tun_tm_remote.execute`
   - Verify: `rebooted_or_skipped` records the decision.
6. Wait for readiness with `cnt_cm_k8s_cluster.get_node_conditions`.
   - Run: `cnt_cm_k8s_cluster.get_node_conditions`
   - Verify: `ready` is true before moving on.
7. Run the node service health profile with `tun_tm_remote.execute`.
   - Run: `tun_tm_remote.execute`
   - Verify: `service_healthy` is true and `health_profile_digest` is returned.
8. Return the node to service with `cnt_cm_k8s_cluster.uncordon_node`.
   - Run: `cnt_cm_k8s_cluster.uncordon_node`
   - Verify: `uncordoned` is returned and the node stays `Ready`.
9. Persist aggregate outcomes once with `graph_write` after every node completes.
   - Run: `graph_write`
   - Verify: `run_outcome_reference` is returned.

## Outputs

- `run_outcome_reference` is returned.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `ordered_targets` lists workers first and control-plane nodes last, and that each is `Ready` | Stop, read the output of `cnt_cm_k8s_cluster.list_nodes`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: `cordoned` is returned and the node shows unschedulable | Inspect conditions via `cnt_cm_k8s_cluster.get_node_conditions`, fix the service and keep the node cordoned until `Ready`. |
| Step 3 fails | The check did not hold: `drained` is returned and that no non-DaemonSet pods remain on it | Stop, read the output of `cnt_cm_k8s_cluster.drain_node`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `patch_status` reports success and `patch_profile_digest` is returned | Stop, read the output of `tun_tm_remote.execute`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: `rebooted_or_skipped` records the decision | Stop, read the output of `tun_tm_remote.execute`, fix the input it names and run the step again. |
| Step 6 fails | The check did not hold: `ready` is true before moving on | Inspect conditions via `cnt_cm_k8s_cluster.get_node_conditions`, fix the service and keep the node cordoned until `Ready`. |
| Step 7 fails | The check did not hold: `service_healthy` is true and `health_profile_digest` is returned | Stop, read the output of `tun_tm_remote.execute`, fix the input it names and run the step again. |
| Step 8 fails | The check did not hold: `uncordoned` is returned and the node stays `Ready` | Inspect conditions via `cnt_cm_k8s_cluster.get_node_conditions`, fix the service and keep the node cordoned until `Ready`. |
| Step 9 fails | The check did not hold: `run_outcome_reference` is returned | Inspect conditions via `cnt_cm_k8s_cluster.get_node_conditions`, fix the service and keep the node cordoned until `Ready`. |
<!-- spec:end -->

### Step 0: list_nodes [mcp_tool: cnt_cm_k8s_cluster.list_nodes]

Read the target cluster through its configured connection reference. Produce an
ordered, deduplicated target list with workers first and control-plane nodes last.
Require every target to be `Ready` and schedulable before any mutation. Abort if
role discovery, health inspection, selection policy, or remote-profile mapping is
incomplete.

Expected: `ordered_targets, baseline_conditions, resolved_reference_status`

### Step 1: cordon_node [depends_on: Step 0] [mcp_tool: cnt_cm_k8s_cluster.cordon_node]

Cordon only the current target. The per-node chain from Steps 1 through 8 is a
strict serial map over `ordered_targets`; never start a second target while the
current target is cordoned or unverified.

Expected: `cordoned`

### Step 2: drain_node [depends_on: Step 1] [mcp_tool: cnt_cm_k8s_cluster.drain_node]

Drain the current target with DaemonSets ignored and deployment-configured grace
and timeout bounds. If eviction fails, stop the complete run and leave the node
cordoned for operator recovery.

Expected: `drained`

### Step 3: apply_patch [depends_on: Step 2] [mcp_tool: tun_tm_remote.execute]

Execute the approved patch command profile through the target's resolved remote
profile. Do not accept an endpoint, credential, username, or arbitrary shell
command from the workflow payload. A non-zero or indeterminate outcome stops the
run with the node still cordoned.

Expected: `patch_status, patch_profile_digest`

### Step 4: check_reboot [depends_on: Step 3] [mcp_tool: tun_tm_remote.execute]

Run the approved reboot-required check from AgentConfig. Emit only a boolean
decision and bounded status metadata.

Expected: `reboot_required`

### Step 5: reboot_if_required [depends_on: Step 4] [mcp_tool: tun_tm_remote.execute]

When `reboot_required` is true, execute the approved reboot action through the
same resolved remote profile. Otherwise record a governed skip. Never treat the
expected transport disconnect during reboot as proof of success.

Expected: `rebooted_or_skipped`

### Step 6: wait_ready [depends_on: Step 5] [mcp_tool: cnt_cm_k8s_cluster.get_node_conditions]

Wait within the configured bound for the current node to report `Ready`. Stop the
run and leave it cordoned on timeout or an ambiguous condition.

Expected: `ready`

### Step 7: verify_node_service [depends_on: Step 6] [mcp_tool: tun_tm_remote.execute]

Run the approved node-service health profile. Require an affirmative result
before returning the node to service.

Expected: `service_healthy, health_profile_digest`

### Step 8: uncordon_node [depends_on: Step 7] [mcp_tool: cnt_cm_k8s_cluster.uncordon_node]

Uncordon the current target and verify it remains `Ready`. Advance the serial map
to the next target only after this step succeeds.

Expected: `uncordoned, settled`

### Step 9: persist_outcome [depends_on: Step 8] [mcp_tool: graph_write]

After every selected node completes, persist privacy-safe aggregate outcomes,
profile digests, and timestamps. Do not retain connection values, endpoints,
credentials, local paths, command output, or operator identity.

Expected: `run_outcome_reference`

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Drain fails on eviction | PodDisruptionBudget blocks or a pod will not terminate | Stop the run, leave the node cordoned and resolve the blocking pod before resuming. |
| Node not `Ready` after reboot | Reboot or kubelet failed to start | Inspect conditions via `cnt_cm_k8s_cluster.get_node_conditions`, fix the service and keep the node cordoned until `Ready`. |
| Reference unresolved | AgentConfig reference missing | Supply the missing Kubernetes or remote-execution reference and restart from Step 0. |
| Patch returns non-zero | Package manager error | Leave the node cordoned, correct the patch profile and rerun that node only. |

## Safety invariants

- Mutate exactly one node at a time; the node chain is never parallelized.
- Stop after any failed drain, patch, reboot recovery, readiness, service-health,
  or uncordon check.
- Derive role order from the cluster; process every control-plane node after all
  selected workers.
- Keep all environment topology and trust material behind AgentConfig references.
- Require an explicit approval before executing the first mutating step.
- Never acknowledge completion until every selected node is healthy and
  schedulable.

## Execution

Run Step 0 first. Map Steps 1 through 8 over `ordered_targets` strictly
sequentially, then run Step 9 once. A condition in Step 5 may skip the reboot
action but may not skip readiness and service verification.

**Execution:** If arbora is reachable, offload the whole DAG via
`graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill)
for true parallel/swarm execution. Otherwise execute the steps natively in
dependency order: run steps with no unmet `depends_on` in parallel, then their
dependents. This workflow's per-node mutation chain is explicitly serial even
when the executor supports parallel work.
