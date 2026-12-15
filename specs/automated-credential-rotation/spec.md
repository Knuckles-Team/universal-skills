# US-AUTOMATED-CREDENTIAL-ROTATION — Holistically rotate fleet secrets with OpenBao

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/automated-credential-rotation/`
Depends-on: OpenBao, Portainer, Keycloak, GitLab/GitHub, rotate-credentials (tools/skills).
Code: `tests/test_automated_credential_rotation.py`

## User Scenarios & Testing

### User Story 1 - Safely rotate fleet secrets with OpenBao as source of truth (Priority: P1)

A sysadmin needs to holistically and safely rotate fleet secrets (GitHub/GitLab PATs, Keycloak OIDC client secrets, database passwords, LLM/API keys, OTEL/tracing-service keys, registry creds) with OpenBao as the source of truth. The workflow rotates at the provider, writes to OpenBao, propagates to consumers, verifies, and revokes the old — never echoing a secret value.

**Acceptance Scenarios**.

1. **Given** a catalog of secrets to rotate, **When** the sysadmin loads automated-credential-rotation, **Then** it builds a rotation plan (dry-run first), rotates each secret at the provider, writes the new value to OpenBao, propagates to consumers (Portainer stack env, Keycloak, meristem config), verifies the new value works at both provider and consumer, and revokes the old credential at the provider. The workflow never echoes a secret value, validates before propagating, and keeps the old until verified.

### User Story 2 - Enforce safety rules (Priority: P1)

The workflow enforces five non-negotiable safety rules: never echo a value, dry-run first, validate before propagate, keep old until verified, per-consumer atomicity.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads the safety section, **Then** it finds all five non-negotiable safety rules explicitly listed.

## Edge Cases

- One consumer fails: do not abort the rest; record partial status.
- Old credential already revoked: note and continue.
- OpenBao unreachable: retry with fallback to .env.

## Requirements

- **FR-001**: The workflow invokes 18 steps. Rows: `US-AUTOMATED-CREDENTIAL-ROTATION-R001`, `US-AUTOMATED-CREDENTIAL-ROTATION-R001.1` to `.18`.
- **FR-002**: The workflow enforces five safety rules. Rows: `US-AUTOMATED-CREDENTIAL-ROTATION-R002`.
- **FR-003**: The workflow supports a 6-month rotation policy. Rows: `US-AUTOMATED-CREDENTIAL-ROTATION-R003`.

## Success Criteria

- **SC-001**: The workflow rotates all secrets in the catalog safely. Rows: `US-AUTOMATED-CREDENTIAL-ROTATION-R001.1` through `.18`.
- **SC-002**: All five safety rules are enforced. Rows: `US-AUTOMATED-CREDENTIAL-ROTATION-R002`.

## Assumptions

- OpenBao, Portainer, Keycloak, GitLab/GitHub are accessible.
- rotation_lib.py (stdlib-only, value-free) is available.

## Why a new spec

No spec owns the automated-credential-rotation skill that holistically rotates fleet secrets with OpenBao as source of truth.

## Scope and interfaces

In scope: the automated-credential-rotation skill and its 18 steps with five safety rules.

Out of scope: the individual providers (GitHub, Keycloak, OpenBao, Portainer), the rotation library, and the secret catalog.
