# US-DEPLOY-PLATFORM-STACK — Deploy infrastructure platform via Portainer

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/deploy-platform-stack/`
Part: skills.library — Skill library
Depends-on: discovery-agent, deployer-agent (specialist agents with tools).
Code: `tests/test_deploy_platform_stack.py`

## User Scenarios & Testing

### User Story 1 - Deploy platform stack via Portainer (Priority: P1)

An infrastructure operator needs to deploy an infrastructure platform using docker-compose files and Portainer MCP. The workflow resolves the endpoint, creates the stack, and persists the deployment to the KG.

**Acceptance Scenarios**:.

1. **Given** a docker-compose file and a Portainer endpoint, ** When** the infrastructure-operator loads deploy-platform-stack, ** Then** it calls discovery-agent (resolve endpoint), deployer-agent (create stack via portainer_stack), and persists with graph_write in DAG order.

### User Story 2 - Enforce DAG execution (Priority: P1)

Step 0 (resolve endpoint) and Step 1 (create stack) run in parallel; Step 2 (KG persist) depends on both.

**Acceptance Scenarios**:.

1. **Given** arbora reachable, ** When** the workflow runs, ** Then** it offloads to `graph_orchestrate action=execute_workflow`.

## Edge Cases

- Portainer endpoint not found: retry with different endpoint filter.
- Stack creation fails: check docker-compose file and retry.
- graph_write fails: retry with a simpler node type.

## Requirements

- **FR-001**: The workflow invokes three steps with specialist agents. Rows: `US-DEPLOY-PLATFORM-STACK-R001`, `US-DEPLOY-PLATFORM-STACK-R001.1` to `.3`.
- **FR-002**: The workflow declares parallel execution_mode and two specialist agents. Rows: `US-DEPLOY-PLATFORM-STACK-R002`.
- **FR-003**: The workflow persists the deployment to the KG. Rows: `US-DEPLOY-PLATFORM-STACK-R003`.

## Success Criteria

- **SC-001**: The workflow resolves the endpoint, creates the stack, and persists. Rows: `US-DEPLOY-PLATFORM-STACK-R001.1` through `.3`.
- **SC-002**: The stack appears active with all services running. Rows: `US-DEPLOY-PLATFORM-STACK-R001.2`.

## Assumptions

- The infrastructure-operator agent is available.
- Portainer MCP and docker-compose are accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the deploy-platform-stack workflow that deploys infrastructure platforms via Portainer.

## Scope and interfaces

In scope: the deploy-platform-stack workflow skill and its three steps across two specialist agents.

Out of scope: the Portainer MCP, docker-compose, and the graph database.
