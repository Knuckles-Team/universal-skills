# US-HOST-DOCTOR — Onboard-diagnose a host and remediate under gate

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/host-doctor/`
Part: skills.library — Skill library
Depends-on: discovery-agent, inspector-agent, remediation-agent (specialist agents with tools).
Code: `tests/test_host_doctor.py`

## User Scenarios & Testing

### User Story 1 - Diagnose and remediate a host (Priority: P1)

An infrastructure operator needs to diagnose a host (or fleet) — OS validation + resource utilization + process/zombie/swap inspection + physical-storage/BMC health — and remediate only after explicit per-host approval. Diagnosis is read-only; every change is gated.

**Acceptance Scenarios**:.

1. **Given** a target host, ** When** the infrastructure-operator loads host-doctor, ** Then** it profiles hardware (hardware-profile-sweep), samples utilization (host-resource-sampler), inspects processes (host-process-inspector), checks physical disks (sm_storage_health), presents a dashboard, asks for per-host approval, remediates approved items through systems-issue-troubleshooter, and re-verifies.

### User Story 2 - Enforce user approval gate (Priority: P1)

Every remediation action must have explicit per-host approval. Diagnosis is strictly read-only.

**Acceptance Scenarios**:.

1. **Given** a diagnostic finding, ** When** the workflow reaches Step 5, ** Then** it must get per-host approval before proceeding to Step 6 (remediation).
2. **Given** no approval for a finding, ** When** the workflow runs, ** Then** it skips the remediation for that finding.

## Edge Cases

- Hardware profile fails: retry the discovery-agent step.
- Resource sampler returns no data: retry with different metrics.
- Process inspector returns empty: note and continue.
- User denies all remediation: complete diagnosis without remediation.

## Requirements

- **FR-001**: The workflow invokes seven steps. Rows: `US-HOST-DOCTOR-R001`, `US-HOST-DOCTOR-R001.1` to `.7`.
- **FR-002**: The workflow enforces user approval gate before remediation. Rows: `US-HOST-DOCTOR-R002`.
- **FR-003**: The workflow declares parallel execution_mode and three specialist agents. Rows: `US-HOST-DOCTOR-R003`.

## Success Criteria

- **SC-001**: The workflow completes all diagnostic steps before seeking approval. Rows: `US-HOST-DOCTOR-R001.1` through `.5`.
- **SC-002**: Every remediation has per-host approval. Rows: `US-HOST-DOCTOR-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- tunnel-manager-mcp, systems-manager-mcp, sm_storage_health, and fan-manager IPMI tools are accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the host-doctor workflow that diagnoses and remediates hosts under user approval gate.

## Scope and interfaces

In scope: the host-doctor workflow skill and its seven steps across three specialist agents, including the user approval gate.

Out of scope: the individual MCP servers, IPMI/BMC tools, and the systems-issue-troubleshooter workflow.
