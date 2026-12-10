# US-SSL-EXPIRY-CHECKER — Check SSL/TLS certificate expiration and security grades

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SYSTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/ssl-expiry-checker/`
Part: skills.library — Skill library
Depends-on: systems-manager-mcp (tools).
Code: `tests/test_ssl_expiry_checker.py`

## User Scanners & Testing

### User Story 1 - Check SSL/TLS certificate expiry across domains (Priority: P1)

An operator needs to check SSL/TLS certificate expiration across target domains: establish TLS handshakes, extract certificate parameters, compute days remaining, and assign security grades (EXPIRED/CRITICAL/WARNING/OK).

**Acceptance Scenarios**.

1. **Given** a list of domains, **When** the operator loads ssl-expiry-checker, ** Then** it parses domains/port/timeout inputs, resolves each domain with dig +short (logs DNS errors for non-resolving domains), fetches each certificate with openssl s_client (notAfter date extracted), computes days_remaining and assigns status (EXPIRED/CRITICAL/WARNING/OK), and outputs JSON with domain/status/days_remaining/valid_to for every target.

## Edge Cases

- Domain does not resolve: log DNS error and skip.
- TLS handshake fails: check port and retry.
- Certificate extraction fails: note and continue.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-SSL-EXPIRY-CHECKER-R001`, `US-SSL-EXPIRY-CHECKER-R001.1` to `.3`.
- **FR-002**: The workflow assigns EXPIRED/CRITICAL/WARNING/OK status. Rows: `US-SSL-EXPIRY-CHECKER-R002`.
- **FR-003**: The workflow outputs JSON with domain/status/days_remaining/valid_to. Rows: `US-SSL-EXPIRY-CHECKER-R003`.

## Success Criteria

- **SC-001**: The workflow resolves, fetches, computes, and outputs JSON. Rows: `US-SSL-EXPIRY-CHECKER-R001.1` through `.3`.
- **SC-002**: Status is EXPIRED/CRITICAL/WARNING/OK. Rows: `US-SSL-EXPIRY-CHECKER-R002`.

## Assumptions

- systems-manager-mcp is accessible for TLS handshake.
- openssl s_client is available.

## Why a new spec

No spec owns the ssl-expiry-checker skill that checks SSL/TLS certificate expiration.

## Scope and interfaces

In scope: the ssl-expiry-checker skill and its three steps.

Out of scope: the individual domains, the certificates, and the TLS handshake internals.
