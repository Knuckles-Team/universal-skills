---
name: personal-fitness-trainer
description: >-
  Assesses user fitness goals, queries appropriate strength training exercises, constructs a custom workout routine, and registers it using wger-agent tools.
metadata:
  version: '1.9.0'
  spec_digest: 'b5a41f8c53b9d2ac500a5ce0c477f5cdbf08bf36584497580e814507d2f832c4'
  version: '1.9.0'
  skill_type: workflow
  domain: health-workflows
  agent: health_wellness_coordinator
  team_config:
    name: health_wellness_team
    task_pattern: health monitoring and wellness optimization
    execution_mode: sequential
    specialist_ids:
      - data-collector
      - analyzer-agent
    tool_assignments:
      data-collector: [graph_query]
      analyzer-agent: [graph_analyze]
  tags: ['health', 'workout', 'fitness', 'wger-agent']
  concept: CONCEPT:HEALTH-001
---

# Personal Fitness Trainer Workflow

**CONCEPT:HEALTH-001**

Assesses user fitness goals, queries appropriate strength training exercises, constructs a custom workout routine, and registers it using wger-agent tools.

<!-- spec:begin -->
## Goal

Assesses user fitness goals, queries appropriate strength training exercises, constructs a custom workout routine, and registers it using wger-agent tools.

## Steps

1. Assess goals and query exercises with the `wger_exercise` tool.
   - Run: `wger_exercise`
   - Verify: `exercises` match the muscle group.
2. Create the routine with `wger_routine` and configure it with `wger_routineconfig`.
   - Run: `wger_routine`
   - Verify: The routine lists its days and exercises.
3. Persist with `graph_write`.
   - Run: `graph_write`
   - Verify: A `graph_query` returns the new nodes.

## Outputs

- A `graph_query` returns the new nodes.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `exercises` match the muscle group | Broaden the search query or drop the muscle group filter in `wger_exercise` |
| Step 2 fails | The check did not hold: The routine lists its days and exercises | Stop, read the output of `wger_routine`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: A `graph_query` returns the new nodes | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 0: Fitness Trainer
**Agent**: `data-collector`
**Tools**: `graph_query`

Conduct the user's fitness and muscle group intake assessment. Query the wger exercise database using wger_exercise tool with search query and muscle group parameters to discover target exercises.
Expected: `intake, exercises`

### Step 1: Wger Agent
**Agent**: `analyzer-agent`
**Tools**: `graph_analyze`

Create and configure a personal strength routine. Call the wger_routine tool to create a new routine, and then configure its workout days and exercises using the wger_routineconfig tool.
Expected: `routine, configuration`

### Step 2: KG Persistence [depends_on: wger-agent]
**Agent**: `analyzer-agent`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| No exercises | Query too narrow | Broaden the search query or drop the muscle group filter in `wger_exercise` |
| Routine creation fails | Auth | Check the wger-agent API credentials and call `wger_routine` again |
| Config rejected | Wrong id | Call `wger_routineconfig` with the routine id returned by `wger_routine` |

## Output
- Personal Fitness Trainer results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Human Oversight Required
✅ Critical decisions require human review and approval.

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — Fitness Trainer; Step 1 — Wger Agent
- **After level 0:** Step 2 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
