---
name: deploy-platform-stack
skill_type: workflow
description: >-
  End-to-end deployment of an infrastructure platform using docker-compose files and Portainer MCP.
domain: infrastructure-workflows
agent: infrastructure_operator
team_config:
  name: infrastructure_ops_team
  task_pattern: infrastructure deployment and operations
  execution_mode: parallel
  specialist_ids:
    - discovery-agent
    - deployer-agent
  tool_assignments:
    discovery-agent: [tun_tm_system, tun_tm_hosts]
    deployer-agent: [pt_stack, cnt_cm_compose_operations]
tags: ['deployment', 'portainer', 'docker', 'stack', 'infrastructure']
concept: CONCEPT:INFRA-001
metadata:
  spec_digest: 'dd5c2017030f58d41dd32d3f0a58e1471897dbd725343bc1b8391d31e9a17490'
  version: '1.7.0'
---

# Deploy Platform Stack Workflow

**CONCEPT:INFRA-001**

End-to-end deployment of an infrastructure platform using docker-compose files and Portainer MCP.

## Steps

1. Resolve the target endpoint ID with `portainer_get_endpoints` (Step 0). Verify that the response contains an endpoint with a numeric `id` and the expected name.
2. Create the standalone stack from the docker-compose file with `portainer_stack` (Step 1). Verify that the stack appears in `portainer_stack` list output with status active and that its services are running.
3. Persist the deployment record with `graph_write` (Step 2). Verify that `graph_query` returns the stored stack node linked to the endpoint.

### Step 0: resolve-portainer-endpoint [skill: portainer-mcp]
**Agent**: `discovery-agent`
**Tools**: `tun_tm_system, tun_tm_hosts`

Use `portainer_get_endpoints` to get the endpoint ID where the stack will be deployed.
Expected: `endpoint, id`

### Step 1: create-portainer-stack [skill: portainer-mcp]
**Agent**: `deployer-agent`
**Tools**: `pt_stack, cnt_cm_compose_operations`

Use portainer_stack to create the standalone stack from the docker-compose file.
Expected: `stack, create`

### Step 2: KG Persistence [depends_on: Step 0, Step 1]
**Agent**: `deployer-agent`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| `portainer_get_endpoints` returns an empty list | The Portainer API token lacks access or the URL is wrong | Check the Portainer URL and token configuration and call the tool again with a valid token |
| Stack creation fails with a validation error | The compose file has invalid YAML or a missing variable | Run `docker compose -f <file> config` to find the error, fix it, and recreate the stack |
| Stack name already exists | A previous deployment is still present | Update the existing stack through `portainer_stack` instead, or choose a new stack name |


## Output
- Deploy Platform Stack results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — resolve-portainer-endpoint; Step 1 — create-portainer-stack
- **After level 0:** Step 2 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Deploy infrastructure platform via Portainer

## Steps

1. Initialize academic-alpha-scanner
   - Run: `academic-alpha-scanner.setup`
   - Verify: All inputs available
2. Execute academic-alpha-scanner
   - Run: `academic-alpha-scanner.execute`
   - Verify: Output produced
3. Verify academic-alpha-scanner results
   - Run: `academic-alpha-scanner.verify`
   - Verify: Success criteria met
4. Complete step 1 of agent-browser
   - Run: `agent-browser.step_1`
   - Verify: Step 1 completes successfully
5. Complete step 2 of agent-browser
   - Run: `agent-browser.step_2`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- `graph_query`
- `graph_orchestrate`
- `graph_write`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
<!-- spec:end -->
