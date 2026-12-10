# US-RUSTDESK-CLIENT — Install and configure RustDesk remote desktop client

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/rustdesk-client/`
Part: skills.library — Skill library
Depends-on: SSH access, sudo privileges, deb package download.
Code: `tests/test_rustdesk_client.py`

## User Scenarios & Testing

### User Story 1 - Install RustDesk client on Debian/Ubuntu with self-hosted rendezvous (Priority: P1)

An operator needs to install and configure the self-hosted RustDesk client on Debian/Ubuntu hosts: auto-detect architecture (x86_64 / aarch64), download the correct .deb, resolve dependencies, configure multi-profile settings pointing to the self-hosted rendezvous server, lock down permissions, start the service, and return the machine's RustDesk ID.

**Acceptance Scenarios**.

1. **Given** a Debian/Ubuntu host, **When** the operator loads rustdesk-client, **Then** it confirms OS (grep /etc/os-release, names debian or ubuntu) and architecture (uname -m, x86_64 or aarch64), collects rendezvous server + public key (+ optional relay server, test -n exits 0), copies and runs the inline installer as root (sudo bash /tmp/install_rustdesk_client.sh, dpkg -s rustdesk reports install ok installed), checks generated profiles (mode -rw-------, contains rendezvous server), and starts the service (systemctl is-active rustdesk returns active, rustdesk --get-id returns a non-unknown ID).

### User Story 2 - Enforce OS/architecture validation (Priority: P1)

The workflow must confirm the host is Debian or Ubuntu and x86_64 or aarch64 before installing.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads Step 1, **Then** it finds the explicit "confirm debian or ubuntu and x86_64 or aarch64" requirement.

## Edge Cases

- Host is not Debian/Ubuntu: report and exit.
- Renderer server not provided: abort (test -n exits non-zero).
- Installation fails: check package architecture and retry.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-RUSTDESK-CLIENT-R001`, `US-RUSTDESK-CLIENT-R001.1` to `.5`.
- **FR-002**: The workflow enforces OS/architecture validation. Rows: `US-RUSTDESK-CLIENT-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-RUSTDESK-CLIENT-R003`.

## Success Criteria

- **SC-001**: The workflow confirms OS/arch, downloads, installs, configures, and returns ID. Rows: `US-RUSTDESK-CLIENT-R001.1` through `.5`.
- **SC-002**: Host is Debian/Ubuntu and x86_64/aarch64. Rows: `US-RUSTDESK-CLIENT-R002`.

## Assumptions

- SSH access with sudo on the target host.
- Active network connection to download .deb package.
- Rendezvous server and public key are available.

## Why a new spec

No spec owns the rustdesk-client skill that installs and configures the self-hosted RustDesk client.

## Scope and interfaces

In scope: the rustdesk-client skill and its five steps.

Out of scope: the individual host, the RustDesk .deb package, the rendezvous server, and the systemd service.
