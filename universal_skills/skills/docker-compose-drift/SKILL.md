---
name: docker-compose-drift
skill_type: workflow
description: >-
  Detect drift between a host's running Docker Compose/Swarm state and its git
  configuration, then compile and redeploy the declared configuration where the
  operator confirms remediation. Use when a stack's live state may have diverged
  from its source of truth; this workflow never redeploys without the drift
  report as evidence.
domain: health-workflows
license: MIT
requires: []
agent: infra-health-orchestrator
team_config:
  name: docker-compose-drift-team
  task_pattern: compose drift detection and confirmed remediation
  execution_mode: sequential
  specialist_ids:
    - docker-compose-drift-detector
    - docker-compose-operator
tags: [health, infrastructure, docker, drift]
concept: CONCEPT:HEALTH-001
metadata:
  spec_digest: '58e67bc4d16475fec3f5a49773356dfd963934f7e026cc9ea7be834a8558128b'
  version: '1.7.0'
  author: Knuckles-Team
---

# Docker Compose Drift Workflow

Compose the named atomic skills without adding new comparison logic here.

## Inputs

Provide the target host(s)/stack(s) and the git configuration reference.

## Steps

1. Detect drift by invoking `$docker-compose-drift-detector` with the target stacks and git reference. Verify that `drift_report` contains `drift_detected` and a `severity` value.
2. Remediate confirmed drift by invoking `$docker-compose-operator` with `drift_report` after operator confirmation. Verify that `remediation_result` reports `status` SUCCESS and that rerunning `$docker-compose-drift-detector` shows `drift_detected` false.

### Step 0: docker-compose-drift-detector [skill: docker-compose-drift-detector]

Invoke `$docker-compose-drift-detector` with the workflow inputs to
compare running state against git configuration.

Expected: `drift_report`

### Step 1: docker-compose-operator [skill: docker-compose-operator] [depends_on: Step 0]

Invoke `$docker-compose-operator` with `drift_report` to compile and
redeploy the declared configuration for confirmed drift.

Expected: `remediation_result`

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `drift_report` cannot be produced | `container-manager-mcp` is unreachable or the git reference is wrong | Check the container-manager connection and the git reference input, and re-invoke `$docker-compose-drift-detector` with the corrected values. |
| Remediation attempted without a drift report | Step order was skipped | Stop and run `$docker-compose-drift-detector` first, because redeploy requires the report as evidence. |
| `remediation_result` reports FAILED | Compose manifest invalid or a dependency was down | Read `health_log_summary` from `$docker-compose-operator`, fix the manifest or the dependency and redeploy that stack only. |

## Output

Return `drift_report` and `remediation_result`.

## Execution

- **Run first:** Step 0 — `$docker-compose-drift-detector`.
- **After level 0:** Step 1 — `$docker-compose-operator`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Detect drift and redeploy after operator confirmation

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
- `graph_orchestrate`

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
