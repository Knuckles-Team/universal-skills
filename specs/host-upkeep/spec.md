# US-HOST-UPKEEP — Track patch cadence, backups, certificates, and incidents

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `BUSINESS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/host-upkeep/`
Part: skills.library — Skill library
Depends-on: arbora act/op, tunnel-manager-remote-execution, tunnel-manager-host-inventory, container-manager-lifecycle, lgtm-alertmanager-alerts, uptime-kuma-sync, ssl-certificate-sweep.
Code: `tests/test_host_upkeep.py`

## User Scanners & Testing

### User Story 1 - Track patch cadence, verify backups, check certificates, list incidents (Priority: P1)

An operator needs to track patch cadence, backup verification, restore tests, certificate and domain expiry, and uptime incidents. Uses the production gate — applies patches or restores over live data only with a grant.

**Acceptance Scanners**.

1. **Given** a set of hosts, ** When** the operator loads host-upkeep, ** Then** it tracks patch cadence (act op=inventory.read_patch_status, returns lapsed hosts with age), verifies backups (act op=backup.verify, returns verification results), checks certificate expiry (act op=cert.check_expiry, returns expiring certificates), and lists incidents (act op=incidents.list, returns open/lapsed incidents).

## Edge Cases

- Host not found: ask user for valid host id.
- Backup verify fails: retry with different backup source.
- Certificate check fails: retry with different port.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-HOST-UPKEEP-R001`, `US-HOST-UPKEEP-R001.1` to `.4`.
- **FR-002**: The workflow enforces the production gate before applying patches. Rows: `US-HOST-UPKEEP-R002`.
- **FR-003**: The workflow verifies backups before reporting status. Rows: `US-HOST-UPKEEP-R003`.

## Success Criteria

- **SC-001**: The workflow tracks patches, verifies backups, checks certs, and lists incidents. Rows: `US-HOST-UPKEEP-R001.1` through `.4`.
- **SC-002**: Production gate enforces before patch application. Rows: `US-HOST-UPKEEP-R002`.

## Assumptions

- The arbora MCP server is accessible.
- Tunnel manager, container manager, LGTM, and Uptime Kuma are configured.

## Why a new spec

No spec owns the host-upkeep skill that tracks patch cadence, backups, certificates, and incidents.

## Scope and interfaces

In scope: the host-upkeep skill and its four steps.

Out of scope: the individual hosts, the arbora act/op calls, and the monitored systems.
