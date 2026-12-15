# US-SSH-BOOTSTRAP-WORKFLOW — Interactive SSH key bootstrap for new infrastructure hosts

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/ssh-bootstrap-workflow/`
Depends-on: discovery-agent, deployer-agent, verifier-agent, dns-configurator (specialist agents with tools).
Code: `tests/test_ssh_bootstrap.py`

## User Scenarios & Testing

### User Story 1 - Bootstrap SSH keys for passwordless access (Priority: P1)

An infrastructure operator needs to check existing SSH connectivity, generate RSA keys if missing, distribute them via tunnel-manager to establish passwordless SSH access for future discovery scans.

**Acceptance Scenarios**.

1. **Given** new infrastructure hosts, **When** the operator loads ssh-bootstrap-workflow, **Then** it lists hosts and tests connectivity (tun_tm_hosts), checks/generates RSA keys (ssh-keygen), distributes keys via tunnel-manager, re-tests connectivity (all hosts now report connected), and persists with graph_write.

### User Story 2 - Enforce RSA key generation (Priority: P1)

If no key exists at `~/.ssh/id_rsa`, the workflow must generate one with `ssh-keygen -t rsa -b 4096 -f ~/.ssh/id_rsa`.

**Acceptance Scenarios**.

1. **Given** no existing SSH key, **When** the workflow runs, **Then** it generates a 4096-bit RSA key pair and verifies `ls ~/.ssh/id_rsa.pub` lists the public key.

## Edge Cases

- Host unreachable: retry connectivity check.
- Key generation fails: check disk space and permissions.
- Key distribution fails: retry with different host.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-SSH-BOOTSTRAP-WORKFLOW-R001`, `US-SSH-BOOTSTRAP-WORKFLOW-R001.1` to `.5`.
- **FR-002**: The workflow enforces RSA key generation with 4096-bit key. Rows: `US-SSH-BOOTSTRAP-WORKFLOW-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-SSH-BOOTSTRAP-WORKFLOW-R003`.

## Success Criteria

- **SC-001**: All hosts report connected after bootstrap. Rows: `US-SSH-BOOTSTRAP-WORKFLOW-R001.1` through `.5`.
- **SC-002**: RSA 4096-bit key pair exists. Rows: `US-SSH-BOOTSTRAP-WORKFLOW-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- tunnel-manager-mcp is accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the ssh-bootstrap-workflow that bootstraps SSH keys for passwordless access.

## Scope and interfaces

In scope: the ssh-bootstrap-workflow skill and its five steps across four specialist agents.

Out of scope: the tunnel-manager-mcp, the SSH daemon, and the graph database.
