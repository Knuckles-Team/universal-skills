# US-DEPLOY-OBSERVABILITY-STACK — Deploy Prometheus, Grafana, and Loki

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/deploy-observability-stack/`
Part: skills.library — Skill library
Depends-on: discovery-agent, deployer-agent, verifier-agent, dns-configurator (specialist agents with tools).
Code: `tests/test_deploy_observability_stack.py`

## User Scenarios & Testing

### User Story 1 - Deploy observability stack (Priority: P1)

An infrastructure operator needs to deploy Prometheus (scrape metrics), Grafana (auto-register data sources), Loki (log aggregation), configure dashboards and alert rules, and persist the deployment to the KG.

**Acceptance Scenarios**:.

1. **Given** a target host, ** When** the infrastructure-operator loads deploy-observability-stack, ** Then** it calls discovery-agent (Prometheus), deployer-agent (Grafana), verifier-agent (Loki), and persists in DAG order, returning prometheus-running, grafana-running, loki-running, and KG-persisted deployment node.

### User Story 2 - Enforce DAG execution (Priority: P1)

Steps 1-3 run in parallel (Prometheus, Grafana, Loki); Step 4 depends on all three (dashboard config); Step 5 depends on Step 4 (KG persist).

**Acceptance Scenarios**:.

1. **Given** arbora reachable, ** When** the workflow runs, ** Then** it offloads to `graph_orchestrate action=execute_workflow`.

## Edge Cases

- Prometheus deployment fails: retry the discovery-agent step.
- Grafana data source registration fails: re-run the deployer-agent step.
- graph_write fails: retry with a simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps with specialist agents. Rows: `US-DEPLOY-OBSERVABILITY-STACK-R001`, `US-DEPLOY-OBSERVABILITY-STACK-R001.1` to `.5`.
- **FR-002**: The workflow declares parallel execution_mode and four specialist agents. Rows: `US-DEPLOY-OBSERVABILITY-STACK-R002`.
- **FR-003**: The workflow persists the deployment to the KG. Rows: `US-DEPLOY-OBSERVABILITY-STACK-R003`.

## Success Criteria

- **SC-001**: The workflow deploys Prometheus, Grafana, and Loki in parallel. Rows: `US-DEPLOY-OBSERVABILITY-STACK-R001.1` through `.5`.
- **SC-002**: All three observability services report running. Rows: `US-DEPLOY-OBSERVABILITY-STACK-R001.1` through `.3`.

## Assumptions

- The infrastructure-operator agent is available.
- Docker, prometheus, grafana, and loki are accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the deploy-observability-stack workflow that deploys Prometheus, Grafana, and Loki.

## Scope and interfaces

In scope: the deploy-observability-stack workflow skill and its five steps across four specialist agents.

Out of scope: the Docker daemon, the individual observability services, and the graph database.
