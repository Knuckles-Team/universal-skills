# US-DISK-SPACE-REMEDIATION — Sample resource utilization and safely reclaim disk space

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `HEALTH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/disk-space-remediation/`
Part: skills.library — Skill library
Depends-on: host-resource-sampler, host-disk-reclaimer (atomic skills).
Code: `tests/test_disk_space_remediation.py`

## User Scanners & Testing

### User Story 1 - Sample resources and safely reclaim disk space (Priority: P1)

An infra-health-orchestrator needs to sample a host's resource utilization, discover what consumes disk, and safely reclaim space where under pressure. This workflow never deletes anything outside the reclaimer's own safety checks.

**Acceptance Scanners**.

1. **Given** a target host and reclamation risk tolerance, ** When** the orchestrator loads disk-space-remediation, ** Then** it samples the target host (host-resource-sampler with workflow inputs, resource_sample output lists CPU/memory/disk/load for every target), and reclaims space (host-disk-reclaimer passing resource_sample into it, reclamation_report names each path reclaimed, every action stays inside the reclaimer's safety checks).

## Edge Cases

- Resource sampling fails: retry with different host alias.
- Reclamation fails: check path permissions and retry.
- No space reclaimed: note and continue.

## Requirements

- **FR-001**: The workflow invokes two steps across two atomic skills in sequential mode. Rows: `US-DISK-SPACE-REMEDIATION-R001`, `US-DISK-SPACE-REMEDIATION-R001.1` to `.2`.
- **FR-002**: The workflow enforces read-only safety: no deletion outside reclaimer's checks. Rows: `US-DISK-SPACE-REMEDIATION-R002`.
- **FR-003**: The workflow enforces resource_sample covers every target host. Rows: `US-DISK-SPACE-REMEDIATION-R003`.

## Success Criteria

- **SC-001**: The workflow samples resources and reclaims space. Rows: `US-DISK-SPACE-REMEDIATION-R001.1` through `.2`.
- **SC-002**: No deletion outside reclaimer's safety checks. Rows: `US-DISK-SPACE-REMEDIATION-R002`.

## Assumptions

- The infra-health-orchestrator agent is available.
- host-resource-sampler and host-disk-reclaimer are accessible.

## Why a new spec

No spec owns the disk-space-remediation skill that samples resources and safely reclaims disk space.

## Scope and interfaces

In scope: the disk-space-remediation skill and its two steps across two atomic skills.

Out of scope: the individual host resources, the host-resource-sampler skill, and the host-disk-reclaimer skill.
