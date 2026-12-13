---
name: docker-compose-drift-detector
description: >
  Docker Compose and Swarm configuration drift detection atomic skill.
  Compares running state against git configuration.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '7abbbda6cd17ff1b57d8848d580127e55cad93d0439838becabaf03f685fcc0c'
  version: '1.9.0'
  author: Knuckles-Team
  skill_type: skill
  domain: system
  tags: [docker, swarm, infrastructure, drift]
  requires:
    - container-manager-mcp
---

# Docker Compose Drift Detector Skill

Stateless atomic operation to query Docker containers/Swarm services, retrieve active running configurations, parse reference Compose/YAML template repositories, and perform automated drift detection of images, environments, and mounts.

## Prerequisites

- `container-manager-mcp` — for inspecting active containers, query image manifests, list service definitions, and inspect active cluster configurations.

<!-- spec:begin -->
## Goal

Docker Compose and Swarm configuration drift detection atomic skill.

## Steps

1. Retrieve the running topology using `container-manager-mcp` with the `list_containers` action.
   - Run: `container-manager-mcp`
   - Verify: `active_containers` contains an entry for each targeted container or service with image, env, mounts and replicas.
2. Diff against the reference templates by scanning for `docker-compose.yml` or stack files and comparing resolved values.
   - Run: `docker-compose.yml`
   - Verify: `drift_matrix` maps every mismatched attribute to its `template` and `running` values.
3. Classify and report the drift as `IMAGE_DRIFT`, `ENV_DRIFT` or `SCALE_DRIFT`.
   - Run: `IMAGE_DRIFT`
   - Verify: The report carries a `severity` of NONE, LOW, MEDIUM or HIGH and a `drift_summary`.

## Outputs

- The report carries a `severity` of NONE, LOW, MEDIUM or HIGH and a `drift_summary`.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `active_containers` contains an entry for each targeted container or service with image, env, mounts and replicas | Check the filter value and run `docker ps` on the host, then re-run the retrieval with the correct stack name. |
| Step 2 fails | The check did not hold: `drift_matrix` maps every mismatched attribute to its `template` and `running` values | Confirm the compose file path with `ls` in the repository and re-run the diff against the right file. |
| Step 3 fails | The check did not hold: The report carries a `severity` of NONE, LOW, MEDIUM or HIGH and a `drift_summary` | Stop, read the output of `IMAGE_DRIFT`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 1: retrieve_active_topology
Fetch real-time execution telemetry and configuration parameters from running containers:
- Query active container landscape:
  - Fetch list of running containers or Swarm services via `container-manager-mcp` (e.g., using `list_containers` action).
  - Filter target containers by namespace, stack name, or specific project identifier.
- Inspect detailed configuration properties:
  - Query specific properties of each targeted container or service (image name, image tag, exact registry digest hash, active environment variables, volume mount mappings, network attachments, and replica counts).
- Output parameters:
  - `active_containers`: Mapping of container names to their active running state configuration objects.

### Step 2: diff_configurations [depends_on: retrieve_active_topology]
Locate and parse target Compose template files and execute differential comparison analysis:
- Locate configuration templates:
  - Scan repository folders or target workspace paths for compose files (e.g., `docker-compose.yml`, `caddy-compose.yml`, stack templates).
- Parse and resolve templates:
  - Read target reference compose files.
  - Substitute environment variables and `.env` properties to resolve template values as they would be generated in deployment.
- Granular differential review:
  - Perform element-by-element comparison between the running container configuration and the resolved reference compose file.
  - Compare target fields:
    - **Image/Tag**: Verify if the running tag/digest matches the reference specification.
    - **Environment Overrides**: Compare key-value pairs of active environment variables.
    - **Mount Configuration**: Ensure host paths and container mount points are synchronized.
    - **Replicas/Scale**: Check if active counts match template directives.
- Output parameters:
  - `drift_detected`: Boolean indicating if any differences were discovered.
  - `drift_matrix`: Object mapping each mismatched attribute to its `template` and `running` value.

### Step 3: report_drift_status [depends_on: diff_configurations]
Categorize drift severity and format telemetry reports:
- Classify drift types:
  - `IMAGE_DRIFT`: Indicates container is running an out-of-date image or a different tag compared to the git repository.
  - `ENV_DRIFT`: Indicates missing or mismatched environment configuration keys.
  - `SCALE_DRIFT`: Indicates replica or service sizing mismatch.
- Compile summary payload:
  - Synthesize a comprehensive JSON and Markdown representation of the configuration differences.
- Output parameters:
  - `status`: "SUCCESS" or "FAILED"
  - `drift_summary`: Markdown summary of detected variations.
  - `severity`: String indicating action priority ("NONE", "LOW", "MEDIUM", "HIGH").

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `active_containers` is empty | Wrong namespace or stack filter, or the daemon is unreachable | Check the filter value and run `docker ps` on the host, then re-run the retrieval with the correct stack name. |
| Template values do not resolve | Missing `.env` file or unset variables | Locate the `.env` beside the compose file and supply it before re-running the diff. |
| Every attribute reports drift | Compared against the wrong template path | Confirm the compose file path with `ls` in the repository and re-run the diff against the right file. |
