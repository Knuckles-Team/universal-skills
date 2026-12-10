# US-QUANT-DATA-INGEST — Ingest quantitative trading data via akshare into the Timeseries Memory

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/quant-data-ingest/`
Part: skills.library — Skill library
Depends-on: akshare, graph_orchestrate, graph_query, IntelligenceGraphEngine.
Code: `tests/test_quant_data_ingest.py`

## User Scanners & Testing

### User Story 1 - Fetch, normalize, and store quantitative data via akshare (Priority: P1)

A quant researcher needs to ingest quantitative trading data: identify the asset, timeframe, and macro-indicators, formulate the akshare API call, submit an ingest_akshare task via graph_orchestrate, and verify the data flows into the Time-Series memory.

**Acceptance Scanners**.

1. **Given** a data ingestion request, ** When** the researcher loads quant-data-ingest, ** Then** it identifies the asset, timeframe, and macro indicators (python3 -c "import akshare as ak; print(hasattr(ak, '<function>'))" confirms akshare function exists), formulates the akshare call (symbol, period, date args, sample call returns non-empty DataFrame), submits an ingest_akshare task (graph_orchestrate, returns task id), and queries the Time-Series memory (graph_query for the symbol, returns rows up to the latest requested date).

## User Scanners & Testing

### Failure Recovery

- akshare raises on the call: look up function with dir(akshare) and correct symbol format.
- Task accepted but no data: read task status from graph_orchestrate, rerun with smaller date range.
- Gaps in series: fetch missing window separately and ingest again.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-QUANT-DATA-INGEST-R001`, `US-QUANT-DATA-INGEST-R001.1` to `.4`.
- **FR-002**: The workflow enforces akshare function existence check before calling. Rows: `US-QUANT-DATA-INGEST-R002`.
- **FR-003**: The workflow verifies data flows into the Time-Series memory. Rows: `US-QUANT-DATA-INGEST-R003`.

## Success Criteria

- **SC-001**: The workflow identifies, formulates, submits, and verifies. Rows: `US-QUANT-DATA-INGEST-R001.1` through `.4`.
- **SC-002**: akshare function existence is checked before calling. Rows: `US-QUANT-DATA-INGEST-R002`.

## Assumptions

- akshare is installed and accessible.
- graph_orchestrate and graph_query are accessible.

## Why a new spec

No spec owns the quant-data-ingest skill that ingests quantitative trading data via akshare.

## Scope and interfaces

In scope: the quant-data-ingest skill and its four steps.

Out of scope: the individual data assets, the akshare library, and the Time-Series memory.
