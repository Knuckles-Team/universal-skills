---
name: quant-data-ingest
domain: finance
skill_type: skill
description: Ingest quantitative trading data via akshare into the Timeseries Memory backend.
metadata:
  spec_digest: '91491979afe83028dd55bb8ba89061cfbbeba25b1f0ee8b8d1e85af1a5c5364c'
  version: '1.7.0'
---

# Quant Data Ingest Skill

Use this skill to fetch, normalize, and store high-frequency data using the `akshare` library.

## Workflow

1. Identify the requested asset, timeframe, and macro-indicators.
2. Formulate the `akshare` API call equivalent.
3. Use the `meristem` IntelligenceGraphEngine (via `graph_orchestrate`) to submit an `ingest_akshare` task.
4. Verify the data is flowing into the Time-Series memory abstraction.

## Steps

1. Identify the asset, timeframe and macro indicators requested. Verify that each maps to an `akshare` function by running `python3 -c "import akshare as ak; print(hasattr(ak, '<function>'))"`.
2. Formulate the `akshare` call with symbol, period and date arguments. Verify that a sample call returns a non-empty DataFrame.
3. Submit an `ingest_akshare` task through `graph_orchestrate`. Verify that the call returns a task id.
4. Query the Time-Series memory with `graph_query` for the new data. Verify that a query for the symbol returns rows up to the latest requested date.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| `akshare` raises on the call | Function renamed or symbol malformed | Look the function up with `dir(akshare)` and correct the symbol format |
| Task accepted but no data appears | Ingest task failed downstream | Read the task status from `graph_orchestrate` and rerun with a smaller date range |
| Gaps in the series | Source API rate-limited or returned partial data | Fetch the missing window separately and ingest it again |

## Execution
Dispatch the task to the Knowledge Graph using the orchestration engine.

<!-- spec:begin -->
## Goal

Ingest quantitative trading data via akshare into the Timeseries Memory

## Steps

1. Initialize mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.setup`
   - Verify: All inputs available
2. Execute mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.execute`
   - Verify: Output produced
3. Verify mcp-endpoint-oidc-tls-hardening results
   - Run: `mcp-endpoint-oidc-tls-hardening.verify`
   - Verify: Success criteria met
4. Complete step 1 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 1 completes successfully
5. Complete step 2 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- `graph_query`
- `graph_orchestrate`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
<!-- spec:end -->
