# US-ROTATE-FLEET-PASSWORDS — Set unified OS-account password across fleet

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/rotate-fleet-passwords/`
Part: skills.library — Skill library
Depends-on: rotate-credentials.sh script, ipmitool (optional for BMC), SSH access.
Code: `tests/test_rotate_fleet_passwords.py`

## User Scenarios & Testing

### User Story 1 - Unified password across fleet with optional BMC rotation (Priority: P1)

An operator needs to set one unified OS-account password across many hosts over SSH, and optionally rotate the iDRAC/BMC user, verifying each host and reporting a per-host summary. The workflow never aborts on a bad host — unreachable / sudo-prompting / crashing hosts are reported and skipped.

**Acceptance Scenarios**.

1. **Given** a user and password, **When** the operator loads rotate-fleet-passwords, **Then** it sets the unified password on each host via SSH (chpasswd, verify with passwd -S), optionally rotates iDRAC/BMC user-2 password via ipmitool (in-band, no creds), and reports a per-host OK/FAILED summary. Idempotent, fail-soft.

### User Story 2 - Enforce fail-soft behavior (Priority: P1)

The workflow must never abort on a bad host — unreachable / sudo-prompting / crashing hosts are reported and skipped.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads the workflow description, **Then** it finds the explicit "never abort on a bad host" and "report and skip" requirements.

## Edge Cases

- Host unreachable: report FAILED and continue.
- Sudo prompt fails: report FAILED and continue.
- Host crashes: report FAILED and continue.
- BMC rotation fails: continue with OS rotation.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-ROTATE-FLEET-PASSWORDS-R001`, `US-ROTATE-FLEET-PASSWORDS-R001.1` to `.4`.
- **FR-002**: The workflow enforces fail-soft behavior. Rows: `US-ROTATE-FLEET-PASSWORDS-R002`.
- **FR-003**: The workflow optionally rotates BMC passwords. Rows: `US-ROTATE-FLEET-PASSWORDS-R003`.

## Success Criteria

- **SC-001**: The workflow sets password, verifies, optionally rotates BMC, and reports. Rows: `US-ROTATE-FLEET-PASSWORDS-R001.1` through `.4`.
- **SC-002**: No host aborts the rotation of others. Rows: `US-ROTATE-FLEET-PASSWORDS-R002`.

## Assumptions

- SSH access with passwordless sudo on every host.
- ipmitool available on target hosts (optional for BMC).
- rotate-credentials.sh script is available.

## Why a new spec

No spec owns the rotate-fleet-passwords skill that sets unified OS-account passwords across a fleet.

## Scope and interfaces

In scope: the rotate-fleet-passwords skill and its four steps with fail-soft behavior.

Out of scope: the individual host passwords, the SSH connections, and the ipmitool utility.
