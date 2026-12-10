# US-MCP-SERVICE-SECRET-ONBOARDING — Onboard MCP service auth secrets

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/mcp-service-secret-onboarding/`
Part: skills.library — Skill library
Depends-on: identity-agent, vault-agent, deployer-agent (specialist agents with tools).
Code: `tests/test_mcp_service_secret_onboarding.py`

## User Scenarios & Testing

### User Story 1 - Onboard or rotate MCP service auth secrets end-to-end (Priority: P1)

An infrastructure operator needs to onboard or rotate a fleet MCP service auth secret: provision a Keycloak service-account client, store the secret in OpenBao, inject it into the Portainer stack, redeploy, and verify.

**Acceptance Scenarios**:.

1. **Given** an MCP service returning 401, ** When** the operator loads mcp-service-secret-onboarding, ** Then** it provisions the Keycloak client (kc_clients, kc_realms), writes credentials to OpenBao (open_kv), injects env vars into the Portainer stack (portainer_stack_env.py), redeployes the stack (pt_docker, pt_stack), and confirms the service serves calls successfully.

### User Story 2 - Enforce no human login flows (Priority: P1)

The workflow only provisions service-account clients, not human logins.

**Acceptance Scenarios**:.

1. **Given** the workflow description, ** When** the test reads it, ** Then** it finds the explicit "Do NOT use for human logins" prohibition.

## Edge Cases

- Keycloak provisioning fails: check realm and client configuration.
- OpenBao write fails: verify the vault path and permissions.
- Portainer redeploy fails: check compose file and env vars.

## Requirements

- **FR-001**: The workflow invokes four steps with specialist agents. Rows: `US-MCP-SERVICE-SECRET-ONBOARDING-R001`, `US-MCP-SERVICE-SECRET-ONBOARDING-R001.1` to `.4`.
- **FR-002**: The workflow enforces service-account-only provisioning. Rows: `US-MCP-SERVICE-SECRET-ONBOARDING-R002`.
- **FR-003**: The workflow persists evidence. Rows: `US-MCP-SERVICE-SECRET-ONBOARDING-R003`.

## Success Criteria

- **SC-001**: The workflow provisions, stores, injects, and verifies. Rows: `US-MCP-SERVICE-SECRET-ONBOARDING-R001.1` through `.4`.
- **SC-002**: The service-authenticated call works after deployment. Rows: `US-MCP-SERVICE-SECRET-ONBOARDING-R001.4`.

## Assumptions

- The infrastructure-operator agent is available.
- keycloak-agent, openbao-mcp, portainer-agent are accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the mcp-service-secret-onboarding workflow that provisions MCP service auth secrets end-to-end.

## Scope and interfaces

In scope: the mcp-service-secret-onboarding workflow skill and its four steps across three specialist agents.

Out of scope: the Keycloak server, OpenBao vault, Portainer, and the graph database.
