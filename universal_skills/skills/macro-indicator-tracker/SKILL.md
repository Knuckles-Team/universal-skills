---
name: macro-indicator-tracker
description: >-
  Locate publicly reported macroeconomic indicator releases (CPI, GDP, rates, and
  similar) and ingest them into the Timeseries Memory backend. Use when a
  researcher needs a structured macro-indicator time series as input to another
  pipeline; this workflow does not interpret or forecast regime shifts.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'b9c246c859b94483e9f109294ddb22ec5769c1e7aedc984737bd85a2b2e6d706'
  version: '1.9.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: finance-workflows
  requires: []
  agent: quant-workflow-orchestrator
  team_config:
    name: macro-indicator-tracker-team
    task_pattern: macro-indicator discovery and structured ingestion
    execution_mode: sequential
    specialist_ids:
      - web-search
      - quant-data-ingest
  tags: [finance, macro, ingestion]
  concept: CONCEPT:EE-011
---

# Macro Indicator Tracker Workflow

Compose the named atomic skills without adding interpretation logic here.

## Inputs

Provide the indicator list (e.g. CPI, GDP, policy rate) and the geography/lookback
window.

<!-- spec:begin -->
## Goal

Locate publicly reported macroeconomic indicator releases (CPI, GDP, rates, and similar) and ingest them into the Timeseries Memory backend.

## Steps

1. Locate releases by invoking `$web-search` with the indicator list and lookback.
   - Run: `$web-search`
   - Verify: `macro_source_packet` has a source and value for each indicator.
2. Normalize releases by invoking `$quant-data-ingest` with `macro_source_packet`.
   - Run: `$quant-data-ingest`
   - Verify: `normalized_macro_series` is stored in Timeseries Memory with one series per indicator.

## Outputs

- `normalized_macro_series` is stored in Timeseries Memory with one series per indicator.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `macro_source_packet` has a source and value for each indicator | Stop, read the output of `$web-search`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: `normalized_macro_series` is stored in Timeseries Memory with one series per indicator | Stop, read the output of `$quant-data-ingest`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 0: web-search [skill: web-search]

Invoke `$web-search` with the workflow inputs to locate the latest
publicly reported releases for the requested indicators.

Expected: `macro_source_packet`

### Step 1: quant-data-ingest [skill: quant-data-ingest] [depends_on: Step 0]

Invoke `$quant-data-ingest` with `macro_source_packet` to normalize
the releases into the Timeseries Memory backend.

Expected: `normalized_macro_series`

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Indicator not found | Not yet released or name ambiguous | Use the official name and geography in `$web-search`. |
| Series misaligned | Mixed frequencies | Normalize frequency in the ingest step. |
| Request to forecast a regime shift | Out of scope | Decline, since the workflow does not interpret or forecast. |

## Output

Return `normalized_macro_series`. Does not interpret or forecast a regime shift.

## Execution

- **Run first:** Step 0 — `$web-search`.
- **After level 0:** Step 1 — `$quant-data-ingest`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
