# US-ECOSYSTEM-BOOTSTRAP — Self-deploying bootstrap workflow

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/ecosystem-bootstrap/`
Part: skills.library — Skill library
Depends-on: systems-manager-mcp, container-manager-mcp, portainer-mcp, technitium-dns-mcp, tunnel-manager-mcp, arbora.
Code: `tests/test_ecosystem_bootstrap.py`

## User Scenarios & Testing

### User Story 1 - Bootstrap the full meristem ecosystem on a fresh machine (Priority: P1)

A user needs to self-deploy the complete meristem ecosystem on a fresh machine. The workflow selects a deployment profile, installs prerequisites, deploys core infrastructure, confirms Portainer, deploys platform and MCP services, and registers the topology in the KG.

**Acceptance Scenarios**:.

1. **Given** a fresh machine, ** When** the user runs ecosystem-bootstrap, ** Then** it selects the profile (tiny/single-node-prod/enterprise), installs prerequisites (docker, git, python3), deploys Portainer and Technitium DNS, confirms Portainer is accessible, deploys platform/MCP services through Portainer stacks, and registers the topology as DeploymentManifest nodes in the KG.

### User Story 2 - Enforce three deployment profiles (Priority: P1)

The skill enforces three canonical profiles: tiny (all-local, zero-infra), single-node-prod (one durable host), enterprise (multi-host Kubernetes). Legacy profile names must not be translated.

**Acceptance Scenarios**:.

1. **Given** a deployment profile request, ** When** the workflow runs, ** Then** it only accepts tiny, single-node-prod, or enterprise.

## Edge Cases

- Profile selection fails: retry the questionnaire.
- Prerequisite installation fails: check network and retry.
- Portainer confirmation fails: check connectivity and retry.

## Requirements

- **FR-001**: The workflow invokes six steps. Rows: `US-ECOSYSTEM-BOOTSTRAP-R001`, `US-ECOSYSTEM-BOOTSTRAP-R001.1` to `.6`.
- **FR-002**: The workflow enforces three deployment profiles. Rows: `US-ECOSYSTEM-BOOTSTRAP-R002`.
- **FR-003**: The workflow registers the topology in the KG. Rows: `US-ECOSYSTEM-BOOTSTRAP-R003`.

## Success Criteria

- **SC-001**: The workflow selects a profile, installs prerequisites, and deploys infrastructure. Rows: `US-ECOSYSTEM-BOOTSTRAP-R001.1` through `.6`.
- **SC-002**: Only three canonical profiles are accepted. Rows: `US-ECOSYSTEM-BOOTSTRAP-R002`.

## Assumptions

- The fresh machine has network access for package installation.
- systems-manager-mcp, container-manager-mcp, portainer-mcp, technitium-dns-mcp, tunnel-manager-mcp are available.
- arbora is available for KG registration.

## Why a new spec

No spec owns the ecosystem-bootstrap workflow that self-deploys the full meristem ecosystem.

## Scope and interfaces

In scope: the ecosystem-bootstrap workflow skill and its six steps.

Out of scope: the individual MCP servers, the deployment profile configurations, and the graph database.
