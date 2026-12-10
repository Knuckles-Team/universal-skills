# US-CA-TRUST-PROVISIONER — Bake enterprise CA bundle into host trust stores

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/ca-trust-provisioner/`
Part: skills.library — Skill library
Depends-on: tunnel-manager-mcp, root-CA bundle (PEM).
Code: `tests/test_ca_trust_provisioner.py`

## User Scenarios & Testing

### User Story 1 - Install CA bundle and emit env contract (Priority: P1)

A sysadmin needs to bake an enterprise or self-signed root-CA bundle into every touched host trust store and emit the CA env contract (REQUESTS_CA_BUNDLE, SSL_CERT_FILE, NODE_EXTRA_CA_CERTS, GIT_SSL_CAINFO) for deployed services. The workflow triggers on self-signed cert errors, corporate proxy cert issues, or enterprise CA setup.

**Acceptance Scenarios**.

1. **Given** a root-CA bundle PEM, **When** the sysadmin loads ca-trust-provisioner, **Then** it acquires and validates the bundle (openssl x509 fingerprint), installs into each host's trust store (tunnel-manager-mcp, openssl verify succeeds), emits the CA env contract (all four variables point to existing bundle path), places CA at /etc/docker/certs.d/ (ls -l verifies), and tests an HTTPS call to an internal endpoint (curl returns without cert error).

### User Story 2 - Enforce no TLS verification disabling (Priority: P1)

The workflow must never disable TLS verification — it installs trust instead.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads it, **Then** it finds the explicit "never disable TLS verification" and "install trust instead" rules.

## Edge Cases

- No CA bundle supplied: auto-detect system bundle, emit env contract (no host changes).
- openssl verify fails: check bundle format and retry.
- HTTPS call fails: retry with different endpoint.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-CA-TRUST-PROVISIONER-R001`, `US-CA-TRUST-PROVISIONER-R001.1` to `.5`.
- **FR-002**: The workflow enforces no TLS verification disabling. Rows: `US-CA-TRUST-PROVISIONER-R002`.
- **FR-003**: The workflow emits the four env contract variables. Rows: `US-CA-TRUST-PROVISIONER-R003`.

## Success Criteria

- **SC-001**: The workflow installs CA bundle and emits env contract on all hosts. Rows: `US-CA-TRUST-PROVISIONER-R001.1` through `.5`.
- **SC-002**: TLS verification is never disabled. Rows: `US-CA-TRUST-PROVISIONER-R002`.

## Assumptions

- tunnel-manager-mcp is available.
- OpenSSL and curl are installed on target hosts.

## Why a new spec

No spec owns the ca-trust-provisioner skill that bakes enterprise CA bundles into host trust stores.

## Scope and interfaces

In scope: the ca-trust-provisioner skill and its five steps.

Out of scope: the individual hosts, the CA bundle, and the tunnel-manager-mcp server.
