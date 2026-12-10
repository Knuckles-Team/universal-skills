# US-MCP-CLIENT-ONBOARDER — Onboard, scope, and revoke MCP multiplexer clients

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/mcp-client-onboarder/`
Part: skills.library — Skill library
Depends-on: Keycloak, Eunomia policy manager, reaper (TTL support).
Code: `tests/test_mcp_client_onboarder.py`

## User Scenarios & Testing

### User Story 1 - Onboard MCP multiplexer clients with Keycloak + Eunomia (Priority: P1)

An operator needs to onboard, scope, and revoke clients of the MCP multiplexer: create a Keycloak client_credentials identity, generate an Eunomia policy from a profile (full-access / read-only / server-scoped / role-based), merge into zero-trust policy, support TTL clients with a reaper.

**Acceptance Scenarios**.

1. **Given** a client to onboard, **When** the operator loads mcp-client-onboarder, **Then** it creates a Keycloak client_credentials identity (client_id → agent:<id>), generates an Eunomia policy from the profile (full-access/read-only/server-scoped/role-based), merges the rule into the multiplexer's zero-trust policy (embedded Eunomia file evaluated before per-session visibility middleware), and optionally creates a TTL client with an automatic reaper.

### User Story 2 - Enforce zero-trust resolution order (Priority: P1)

The multiplexer evaluates its embedded Eunomia policy in strict order: default deny, _base-meta-tools, per-client rules. Both Eunomia (principal) and per-session visibility must allow.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads the Access-control model, **Then** it finds the explicit "default_effect: deny, _base-meta-tools, per-client rules" resolution order and "both layers gate a tool" requirement.

## Edge Cases

- Keycloak client creation fails: retry with different client_id.
- Eunomia policy merge fails: fix policy JSON and retry.
- TTL expiry: reaper automatically revokes.

## Requirements

- **FR-001**: The workflow supports four policy profiles. Rows: `US-MCP-CLIENT-ONBOARDER-R001`, `US-MCP-CLIENT-ONBOARDER-R001.1` to `.4`.
- **FR-002**: The workflow enforces zero-trust resolution order. Rows: `US-MCP-CLIENT-ONBOARDER-R002`.
- **FR-003**: The workflow supports TTL clients with auto-reaper. Rows: `US-MCP-CLIENT-ONBOARDER-R003`.

## Success Criteria

- **SC-001**: The workflow creates identity (Keycloak), authorization (Eunomia), and optional TTL (reaper). Rows: `US-MCP-CLIENT-ONBOARDER-R001.1` through `.4`.
- **SC-002**: Both Eunomia and per-session layers gate each tool. Rows: `US-MCP-CLIENT-ONBOARDER-R002`.

## Assumptions

- Keycloak is accessible for client_credentials provisioning.
- Eunomia policy management is accessible.
- The MCP multiplexer is configured with zero-trust policy.

## Why a new spec

No spec owns the mcp-client-onboarder skill that onboards, scopes, and revokes MCP multiplexer clients.

## Scope and interfaces

In scope: the mcp-client-onboarder skill and its four policy profiles with zero-trust enforcement.

Out of scope: the individual Keycloak realms, the Eunomia policy engine, and the MCP multiplexer.
