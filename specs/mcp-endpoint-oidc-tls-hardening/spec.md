# US-MCP-ENDPOINT-oidc-tls-hardening — Enforce OIDC and TLS on MCP endpoints

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/mcp-endpoint-oidc-tls-hardening/`
Part: skills.library — Skill library
Depends-on: config-agent, identity-agent, deployer-agent, tls-agent, verify-agent, evidence-agent (specialist agents with tools).
Code: `tests/test_mcp_endpoint_oidc_tls_hardening.py`

## User Scenarios & Testing

### User Story 1 - Enforce OIDC bearer validation and TLS on MCP endpoints (Priority: P1)

An infrastructure operator needs to enforce OIDC bearer validation and verified TLS on a Kubernetes-hosted MCP endpoint. All environment values remain in AgentConfig or referenced providers.

**Acceptance Scenarios**:.

1. **Given** an MCP endpoint, ** When** the operator loads mcp-endpoint-oidc-tls-hardening, ** Then** it configures OIDC bearer validation, enforces TLS certificates, deploys the hardened endpoint, verifies the TLS connection, runs OIDC validation, and persists evidence through six specialist agents in sequential order.

### User Story 2 - Enforce no raw credentials in workflow inputs (Priority: P1)

Workflow inputs and retained evidence contain only opaque reference names and digests.

**Acceptance Scenarios**:.

1. **Given** the workflow text, ** When** the test reads it, ** Then** no raw credentials, certificates, or tokens appear in the skill text.

## Edge Cases

- OIDC validation fails: check the audience and issuer in AgentConfig.
- TLS certificate expired: reference the certificate renewal profile.
- Verification fails: check the verifier profile configuration.

## Requirements

- **FR-001**: The workflow invokes six steps with specialist agents. Rows: `US-MCP-ENDPOINT-oidc-tls-hardening-R001`, `US-MCP-ENDPOINT-oidc-tls-hardening-R001.1` to `.6`.
- **FR-002**: The workflow enforces no raw credentials in inputs. Rows: `US-MCP-ENDPOINT-oidc-tls-hardening-R002`.
- **FR-003**: The workflow persists evidence. Rows: `US-MCP-ENDPOINT-oidc-tls-hardening-R003`.

## Success Criteria

- **SC-001**: The workflow configures OIDC and TLS in the correct order. Rows: `US-MCP-ENDPOINT-oidc-tls-hardening-R001.1` through `.6`.
- **SC-002**: No raw credentials appear in inputs or evidence. Rows: `US-MCP-ENDPOINT-oidc-tls-hardening-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- AgentConfig references for identity, deployment, certificate, trust, and verifier profiles are available.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the mcp-endpoint-oidc-tls-hardening workflow that enforces OIDC and TLS on MCP endpoints.

## Scope and interfaces

In scope: the mcp-endpoint-oidc-tls-hardening workflow skill and its six steps across six specialist agents.

Out of scope: the individual MCP endpoints, the OIDC provider, the TLS certificate authority, and the graph database.
