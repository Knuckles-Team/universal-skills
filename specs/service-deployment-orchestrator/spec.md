# US-SERVICE-DEPLOYMENT-ORCHESTRATOR — Deploy containerized service end-to-end

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/service-deployment-orchestrator/`
Part: skills.library — Skill library
Depends-on: gitlab-repository-seeder, dns-record-manager, caddy-route-manager, keycloak-client-onboarder, portainer-sync-agent (specialist agents with tools).
Code: `tests/test_service_deployment_orchestrator.py`

## User Scenarios & Testing

### User Story 1 - Deploy service end-to-end from AgentConfig (Priority: P1)

An infrastructure operator needs to deploy a containerized service through configured source-control, DNS, routing, OIDC, registry, orchestrator, and health-monitor providers. Every step accepts named AgentConfig references; provider URLs, credentials, and local paths remain external.

**Acceptance Scenarios**.

1. **Given** a service spec, **When** the operator loads service-deployment-orchestrator, **Then** it gathers the service contract, provisions GitLab repo (gitlab-repository-seeder), registers DNS (dns-record-manager), generates Caddy routes (caddy-route-manager), onboards OIDC client (keycloak-client-onboarder), deploys the stack (portainer-sync-agent), and persists with graph_write. The workflow enforces no raw endpoints, credentials, or hostnames in inputs.

### User Story 2 - Enforce no raw credentials (Priority: P1)

Workflow inputs and retained evidence contain only opaque reference names and digests. No raw endpoints, credentials, hostnames, nodes, namespaces, or local paths.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads it, **Then** no raw credentials, URLs, or hostnames appear in the skill text.
2. **Given** an insecure registry fallback, **When** the workflow runs, **Then** it rejects it (never enable insecure registry).

## Edge Cases

- GitLab repo provision fails: retry with different repo name.
- DNS registration fails: retry with different record type.
- Caddy reload fails: check Caddyfile syntax.
- OIDC client creation fails: check realm and client config.
- Portainer deploy fails: check compose file and env vars.

## Requirements

- **FR-001**: The workflow invokes five steps across five specialist providers. Rows: `US-SERVICE-DEPLOYMENT-ORCHESTRATOR-R001`, `US-SERVICE-DEPLOYMENT-ORCHESTRATOR-R001.1` to `.6`.
- **FR-002**: The workflow enforces no raw credentials in inputs. Rows: `US-SERVICE-DEPLOYMENT-ORCHESTRATOR-R002`.
- **FR-003**: The workflow never enables insecure registry fallback. Rows: `US-SERVICE-DEPLOYMENT-ORCHESTRATOR-R003`.
- **FR-004**: The workflow persists results to the KG. Rows: `US-SERVICE-DEPLOYMENT-ORCHESTRATOR-R004`.

## Success Criteria

- **SC-001**: All five deployment steps complete in order. Rows: `US-SERVICE-DEPLOYMENT-ORCHESTRATOR-R001.1` through `.6`.
- **SC-002**: No raw credentials appear in inputs or evidence. Rows: `US-SERVICE-DEPLOYMENT-ORCHESTRATOR-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- GitLab CE, Technitium DNS, Caddy, Keycloak, Portainer, and agent-config are accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the service-deployment-orchestrator workflow that deploys containerized services end-to-end.

## Scope and interfaces

In scope: the service-deployment-orchestrator workflow skill and its five steps across five specialist agents.

Out of scope: the individual MCP servers, the AgentConfig system, and the graph database.
