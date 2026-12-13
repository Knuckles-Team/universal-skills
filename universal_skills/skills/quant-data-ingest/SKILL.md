---
name: quant-data-ingest
description: Ingest quantitative trading data via akshare into the Timeseries Memory backend.
metadata:
  version: '1.9.0'
  spec_digest: '6be929f84f05a5a40ad14d6fa813d5d9315a9144b56a85fcfbc640a8f0e53a14'
  version: '1.9.0'
  domain: finance
  skill_type: skill
---

# Quant Data Ingest Skill

Use this skill to fetch, normalize, and store high-frequency data using the `akshare` library.

## Workflow

1. Identify the requested asset, timeframe, and macro-indicators.
2. Formulate the `akshare` API call equivalent.
3. Use the `meristem` IntelligenceGraphEngine (via `graph_orchestrate`) to submit an `ingest_akshare` task.
4. Verify the data is flowing into the Time-Series memory abstraction.

<!-- spec:begin -->
## Goal

Ingest quantitative trading data via akshare into the Timeseries Memory backend.

## Steps

1. Identify the asset, timeframe and macro indicators requested.
   - Run: `akshare`
   - Verify: Each maps to an `akshare` function by running `python3 -c "import akshare as ak; print(hasattr(ak, '<function>'))"`.
2. Formulate the `akshare` call with symbol, period and date arguments.
   - Run: `akshare`
   - Verify: A sample call returns a non-empty DataFrame.
3. Submit an `ingest_akshare` task through `graph_orchestrate`.
   - Run: `ingest_akshare`
   - Verify: The call returns a task id.
4. Query the Time-Series memory with `graph_query` for the new data.
   - Run: `graph_query`
   - Verify: A query for the symbol returns rows up to the latest requested date.

## Outputs

- A query for the symbol returns rows up to the latest requested date.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Each maps to an `akshare` function by running `python3 -c "import akshare as ak; print(hasattr(ak, '<function>'))"` | Look the function up with `dir(akshare)` and correct the symbol format |
| Step 2 fails | The check did not hold: A sample call returns a non-empty DataFrame | Look the function up with `dir(akshare)` and correct the symbol format |
| Step 3 fails | The check did not hold: The call returns a task id | Read the task status from `graph_orchestrate` and rerun with a smaller date range |
| Step 4 fails | The check did not hold: A query for the symbol returns rows up to the latest requested date | Fetch the missing window separately and ingest it again |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| `akshare` raises on the call | Function renamed or symbol malformed | Look the function up with `dir(akshare)` and correct the symbol format |
| Task accepted but no data appears | Ingest task failed downstream | Read the task status from `graph_orchestrate` and rerun with a smaller date range |
| Gaps in the series | Source API rate-limited or returned partial data | Fetch the missing window separately and ingest it again |

## Execution
Dispatch the task to the Knowledge Graph using the orchestration engine.
