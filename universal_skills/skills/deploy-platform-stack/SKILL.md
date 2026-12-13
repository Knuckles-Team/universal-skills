---
name: deploy-platform-stack
description: >-
  End-to-end deployment of an infrastructure platform using docker-compose files and Portainer MCP.
metadata:
  version: '1.9.0'
  spec_digest: '4e929b3895efe2ce270c6c14e9a069a026a672090987d06ff9e02b78d821bcf7'
  version: '1.9.0'
  skill_type: workflow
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
---

# Deploy Platform Stack Workflow

**CONCEPT:INFRA-001**

End-to-end deployment of an infrastructure platform using docker-compose files and Portainer MCP.

<!-- spec:begin -->
## Goal

End-to-end deployment of an infrastructure platform using docker-compose files and Portainer MCP.

## Steps

1. Resolve the target endpoint ID with `portainer_get_endpoints` (Step 0).
   - Run: `portainer_get_endpoints`
   - Verify: The response contains an endpoint with a numeric `id` and the expected name.
2. Create the standalone stack from the docker-compose file with `portainer_stack` (Step 1).
   - Run: `portainer_stack`
   - Verify: The stack appears in `portainer_stack` list output with status active and that its services are running.
3. Persist the deployment record with `graph_write` (Step 2).
   - Run: `graph_write`
   - Verify: `graph_query` returns the stored stack node linked to the endpoint.

## Outputs

- `graph_query` returns the stored stack node linked to the endpoint.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The response contains an endpoint with a numeric `id` and the expected name | Check the Portainer URL and token configuration and call the tool again with a valid token |
| Step 2 fails | The check did not hold: The stack appears in `portainer_stack` list output with status active and that its services are running | Run `docker compose -f <file> config` to find the error, fix it, and recreate the stack |
| Step 3 fails | The check did not hold: `graph_query` returns the stored stack node linked to the endpoint | Update the existing stack through `portainer_stack` instead, or choose a new stack name |
<!-- spec:end -->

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
