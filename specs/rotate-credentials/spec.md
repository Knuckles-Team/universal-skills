# US-ROTATE-CREDENTIALS — Governed fleet credential rotation with AgentConfig

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/rotate-credentials/`
Part: skills.library — Skill library
Depends-on: AgentConfig profiles (rotation_profile_ref, inventory, remote-execution, account-selector, secret-generator, verification/rollback policy, BMC provider).
Code: `tests/test_rotate_credentials.py`

## User Scenarios & Testing

### User Story 1 - Governed host-credential rotation campaign (Priority: P1)

An operator needs to rotate operating-system account or BMC credentials across an AgentConfig-managed host selection through governed remote and secret-provider profiles. The workflow requires a rotation_profile_ref resolving to inventory, remote-execution provider, account-selector, secret generator/store, verification and rollback policy, and optional BMC provider.

**Acceptance Scenarios**.

1. **Given** a rotation_profile_ref, **When** the operator loads rotate-credentials, **Then** it resolves the profile (inventory + target-selector, remote-execution provider, account-selector, secret generator/store, verification + rollback policy, optional BMC provider), rejects unresolved references and profiles exposing secret values, does not accept credentials from chat/args/env/plaintext, prefers unique credentials per target (shared recovery requires explicit policy + approval), rotates credentials at the provider, verifies at the target, and optionally rolls back on failure.

### User Story 2 - Enforce no plaintext credentials (Priority: P1)

The workflow must reject credentials from chat, command arguments, environment variables, plaintext files, or workflow output.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads the Runtime contract, **Then** it finds the explicit "reject unresolved references" and "do not accept credentials" requirements.

## Edge Cases

- Rotation_profile_ref unresolved: reject and ask for a valid ref.
- Verification fails at target: rollback to previous credential.
- BMC rotation fails: report and continue with OS rotation.

## Requirements

- **FR-001**: The workflow invokes four profile resolution steps. Rows: `US-ROTATE-CREDENTIALS-R001`, `US-ROTATE-CREDENTIALS-R001.1` to `.4`.
- **FR-002**: The workflow enforces no plaintext credentials. Rows: `US-ROTATE-CREDENTIALS-R002`.
- **FR-003**: The workflow supports verification and rollback. Rows: `US-ROTATE-CREDENTIALS-R003`.

## Success Criteria

- **SC-001**: The workflow resolves the profile, rotates, verifies, and rolls back. Rows: `US-ROTATE-CREDENTIALS-R001.1` through `.4`.
- **SC-002**: No plaintext credentials are accepted. Rows: `US-ROTATE-CREDENTIALS-R002`.

## Assumptions

- AgentConfig is available with valid profile references.
- Remote execution provider (SSH) is accessible on target hosts.
- Secret generator/store is accessible (OpenBao/Vault).

## Why a new spec

No spec owns the rotate-credentials skill that performs governed fleet credential rotation.

## Scope and interfaces

In scope: the rotate-credentials skill and its four profile resolution steps.

Out of scope: the individual host credentials, the AgentConfig system, and the secret provider.
