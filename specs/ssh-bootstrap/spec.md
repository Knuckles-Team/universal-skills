# US-SSH-BOOTSTRAP — Set up SSH access on a single host

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/ssh-bootstrap/`
Part: skills.library — Skill library
Depends-on: SSH access, sudo privileges, ssh-keygen.
Code: `tests/test_ssh_bootstrap.py`

## User Scenarios & Testing

### User Story 1 - Bootstrap SSH on a single host (Priority: P1)

An operator needs to set up SSH access on a single host: verify SSH access, generate SSH keys if missing, and distribute the public key to establish passwordless SSH access.

**Acceptance Scenarios**.

1. **Given** a target host, **When** the operator loads ssh-bootstrap, **Then** it tests SSH connectivity (ssh host true, returns 0), checks for existing SSH key (ls ~/.ssh/id_rsa, generates if absent with ssh-keygen -t rsa -b 4096), distributes the public key (ssh-copy-id or manual authorized_keys append), and re-tests connectivity (returns 0, passwordless).

## Edge Cases

- Host unreachable: check network and retry.
- SSH key generation fails: check disk space and permissions.
- Key distribution fails: verify SSH access and retry.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-SSH-BOOTSTRAP-R001`, `US-SSH-BOOTSTRAP-R001.1` to `.4`.
- **FR-002**: The workflow generates RSA 4096-bit keys. Rows: `US-SSH-BOOTSTRAP-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-SSH-BOOTSTRAP-R003`.

## Success Criteria

- **SC-001**: The workflow tests connectivity, generates keys, distributes, and verifies. Rows: `US-SSH-BOOTSTRAP-R001.1` through `.4`.
- **SC-002**: RSA 4096-bit key pair is generated. Rows: `US-SSH-BOOTSTRAP-R002`.

## Assumptions

- SSH access with password or sudo on the target host.
- ssh-keygen and ssh-copy-id (or manual authorized_keys) are available.

## Why a new spec

No spec owns the ssh-bootstrap skill that sets up SSH access on a single host.

## Scope and interfaces

In scope: the ssh-bootstrap skill and its four steps.

Out of scope: the individual host, the SSH daemon, and the SSH key generation tools.
