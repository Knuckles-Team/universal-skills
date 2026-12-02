---
name: brand-identity-generator
skill_type: workflow
description: >-
  Generate a comprehensive brand identity system (logo concepts, color palette,
  typography scale, imagery direction, voice/tone) and render matching visual
  asset mockups. Use when establishing a new brand or evolving an existing one;
  this workflow does not publish or register any trademark.
domain: social-workflows
license: MIT
requires: []
agent: content-orchestrator
team_config:
  name: brand-identity-generator-team
  task_pattern: brand identity system and visual mockup generation
  execution_mode: sequential
  specialist_ids:
    - brand-guidelines
    - canvas-design
tags: [social, branding, design]
concept: CONCEPT:SOCIAL-001
metadata:
  spec_digest: 'cf03d801b9ad6c0dc7cefd9326138774a4d8878e5928f88bcf699c58ef369775'
  version: '1.7.0'
  author: Knuckles-Team
---

# Brand Identity Generator Workflow

Compose the named atomic skills without adding trademark or legal logic here.

## Inputs

Provide the brand name, mission/positioning, target audience, and any existing
visual constraints.

## Steps

1. Collect the brand name, mission, target audience and visual constraints from the caller into one inputs file such as `brand-inputs.md`. Verify that all four inputs are written down before any skill runs.
2. Generate the brand identity system with the `brand-guidelines` skill (Step 0). Verify that `brand_identity_system` covers the brand name, positioning, audience and visual rules.
3. Render matching visual asset mockups with the `canvas-design` skill from `brand_identity_system` (Step 1). Verify that `brand_asset_mockups` lists at least one asset and that `ls` shows the rendered files.

### Step 0: brand-guidelines [skill: brand-guidelines]

Invoke `$brand-guidelines` with the workflow inputs to generate the
brand identity system.

Expected: `brand_identity_system`

### Step 1: canvas-design [skill: canvas-design] [depends_on: Step 0]

Invoke `$canvas-design` with `brand_identity_system` to render
matching visual asset mockups.

Expected: `brand_asset_mockups`

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| `brand_identity_system` is generic | The mission or audience input was vague | Ask the caller for a concrete positioning statement and target audience, and rerun the `brand-guidelines` skill |
| Mockups ignore the identity rules | `canvas-design` ran without `brand_identity_system` | Pass the full `brand_identity_system` output into Step 1 and render again |
| No mockup files are listed | The render step wrote to a different directory | Check the output path reported by `canvas-design` and move the files to the expected location |


## Output

Return `brand_identity_system` and `brand_asset_mockups`. Does not publish or
register any trademark.

## Execution

- **Run first:** Step 0 — `$brand-guidelines`.
- **After level 0:** Step 1 — `$canvas-design`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Generate brand identity system and visual mockups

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
