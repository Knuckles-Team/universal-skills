# US-UNATTENDED-LOOP-DRIVER — Run the agent harness unattended behind a permission fence

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `AGENT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/unattended-loop-driver/`
Depends-on: the agent harness, arbora Loop engine, governance-derived permission fence.
Code: `tests/test_unattended_loop_driver.py`

## User Scanners & Testing

### User Story 1 - Run autonomous build session with permission fence (Priority: P1)

An operator needs to run the agent harness unattended ("while you sleep") to drive the arbora Loop engine — feature extraction + innovation distillation — behind a governance-derived permission fence. The loop is governed by SAFE-1.8, OS-5.40, OS-5.41, ECO-4.47.

**Acceptance Scanners**.

1. **Given** a request to run the loop unattended, ** When** the operator loads unattended-loop-driver, ** Then** it starts the agent harness in unattended mode (drives arbora Loop engine feature extraction + innovation distillation), enforces the governance-derived permission fence (SAFE-1.8, OS-5.40, OS-5.41, ECO-4.47), and reports results when complete.

## Edge Cases

- The agent harness fails to start: check config and retry.
- Permission fence violation: abort and report.
- Loop engine unreachable: retry with different transport.

## Requirements

- **FR-001**: The workflow invokes one unattended step with governance fence. Rows: `US-UNATTENDED-LOOP-DRIVER-R001`, `US-UNATTENDED-LOOP-DRIVER-R001.1` to `.5`.
- **FR-002**: The workflow enforces governance-derived permission fence (SAFE-1.8). Rows: `US-UNATTENDED-LOOP-DRIVER-R002`.
- **FR-003**: The workflow drives feature extraction + innovation distillation. Rows: `US-UNATTENDED-LOOP-DRIVER-R003`.

## Success Criteria

- **SC-001**: The workflow starts the agent harness and drives the loop. Rows: `US-UNATTENDED-LOOP-DRIVER-R001.1` through `.5`.
- **SC-002**: Governance fence is enforced throughout execution. Rows: `US-UNATTENDED-LOOP-DRIVER-R002`.

## Assumptions

- The agent harness is installed and accessible.
- Arbora Loop engine is available.
- Governance-derived permission fence is configured.

## Why a new spec

No spec owns the unattended-loop-driver skill that runs the agent harness unattended behind a permission fence.

## Scope and interfaces

In scope: the unattended-loop-driver skill and its unattended execution step.

Out of scope: the individual loop operations, the agent harness client, and the permission fence configuration.
