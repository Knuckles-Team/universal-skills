# US-K8S-NODE-ROLLING-UPDATE — Rolling OS updates across a Kubernetes cluster

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/k8s-node-rolling-update/`
Part: skills.library — Skill library
Depends-on: systems-manager, devops-engineer (specialist agents with tools).
Code: `tests/test_k8s_node_rolling_update.py`

## User Scenarios & Testing

### User Story 1 - Roll OS updates one node at a time (Priority: P1)

An infrastructure operator needs to roll OS updates across a Kubernetes cluster one node at a time, preserving workload availability. The workflow discovers targets (workers first, control-plane last), cordon, drain, patch, reboot (only if needed), verify readiness, and uncordon.

**Acceptance Scenarios**:.

1. **Given** a Kubernetes cluster needing OS updates, ** When** the infrastructure-operator loads k8s-node-rolling-update, ** Then** it discovers healthy targets (workers first, control-plane last), cordon with approval, drain, patch through AgentConfig-resolved remote connection, reboot only if required, verify readiness, and uncordon. The workflow enforces sequential execution.

### User Story 2 - Enforce sequential node-by-node updates (Priority: P1)

The workflow must update nodes one at a time. Only one node is cordoned/drain/patched at a time.

**Acceptance Scenarios**:.

1. **Given** a cluster with 10 nodes, ** When** the workflow runs, ** Then** it processes nodes sequentially, one at a time, preserving availability on remaining nodes.

## Edge Cases

- Node not Ready after patch: abort the update and alert.
- Reboot required but network unreachable: retry connectivity.
- Drain fails (non-DaemonSet pods remain): note pods and retry drain.

## Requirements

- **FR-001**: The workflow invokes seven steps. Rows: `US-K8S-NODE-ROLLING-UPDATE-R001`, `US-K8S-NODE-ROLLING-UPDATE-R001.1` to `.7`.
- **FR-002**: The workflow enforces sequential node-by-node updates. Rows: `US-K8S-NODE-ROLLING-UPDATE-R002`.
- **FR-003**: The workflow resolves AgentConfig references at runtime. Rows: `US-K8S-NODE-ROLLING-UPDATE-R003`.

## Success Criteria

- **SC-001**: The workflow updates nodes sequentially (workers first, control-plane last). Rows: `US-K8S-NODE-ROLLING-UPDATE-R001.1` through `.7`.
- **SC-002**: Workload availability is preserved throughout the update. Rows: `US-K8S-NODE-ROLLING-UPDATE-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- cnt_cm_k8s_cluster and tun_tm_remote tools are accessible.
- AgentConfig references for Kubernetes and remote execution are available.

## Why a new spec

No spec owns the k8s-node-rolling-update workflow that rolls OS updates across a Kubernetes cluster.

## Scope and interfaces

In scope: the k8s-node-rolling-update workflow skill and its seven steps across two specialist agents.

Out of scope: the Kubernetes API, the individual nodes, the AgentConfig system, and the patch profiles.
