# US-ALTERNATIVE-DATA-PIPELINE — Discover, fetch, and normalize alt-data

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `MERISTEM-ORCH-R001`.

## Delivery mapping

Component: `universal_skills/skills/alternative-data-pipeline/`
Depends-on: web-search, web-crawler, quant-data-ingest, data-quality-auditor (atomic skills).
Code: `tests/test_alternative_data_pipeline.py`

## User Scenarios & Testing

### User Story 1 - Ingest alternative data from web sources (Priority: P1)

A quant researcher needs non-traditional (web/news-sourced) market-data signals. The workflow discovers sources via web-search, fetches content via web-crawler, normalizes via quant-data-ingest, and checks quality via data-quality-auditor.

**Acceptance Scenarios**:

1. **Given** a target universe, source categories, and lookback window, **When** the quant-workflow-orchestrator loads alternative-data-pipeline, **Then** it calls web-search, web-crawler, quant-data-ingest, and data-quality-auditor in sequential order, and returns normalized_alt_dataset and quality_report.

2. **Given** the workflow output, **When** the test reads the output section, **Then** it finds the prohibition "Do not place or recommend trades" and the two output fields.

### User Story 2 - Enforce the no-trade boundary (Priority: P1)

This workflow never places or recommends trades. It is purely a data ingestion pipeline.

The researcher needs a data-only run, so ingestion never turns into a trade.

**Acceptance Scenarios**:

1. **Given** any input configuration, **When** the workflow runs, **Then** the output contains only normalized_alt_dataset and quality_report.
2. **Given** the workflow text, **When** the test checks for trade prohibitions, **Then** it finds "Do not place or recommend trades from this data alone."

### User Story 3 - Recover from data pipeline failures (Priority: P2)

The workflow declares four failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:

1. **Given** source packet is empty, **When** the workflow detects this, **Then** it broadens source categories or lookback window and re-invokes web-search.
2. **Given** crawl returns blank pages, **When** the workflow detects this, **Then** it drops that URL from the packet and substitutes another source.
3. **Given** ingest rejects records, **When** the workflow detects this, **Then** it fixes the field mapping and re-ingests.
4. **Given** quality report fails rules, **When** the workflow detects this, **Then** it removes duplicates or re-crawls the gap period and re-runs data-quality-auditor.

### User Story 4 - Run as a sequential DAG with arbora offload (Priority: P2)

The workflow declares execution_mode: sequential and specialist_ids. The Execution section states arbora offload or native sequential execution.

The person who runs it needs a declared step order with or without arbora, so results do not depend on where it runs.

**Acceptance Scenarios**:

1. **Given** arbora reachable, **When** the workflow runs, **Then** the Execution section states to offload via `graph_orchestrate action=execute_workflow`.
2. **Given** arbora not reachable, **When** the workflow runs natively, **Then** Step 0 runs first, Step 1 after Step 0, Step 2 after Step 1, Step 3 after Step 2 — in strict sequential order.

## Edge Cases

- Source packet is empty (too narrow filters): the recovery broadens the search.
- Crawl returns blank pages (site blocks): the recovery drops the URL and substitutes.
- Ingest rejects records (parsing issues): the recovery fixes field mapping.
- Quality report fails rules: the recovery removes duplicates or re-crawls.

## Requirements

- **FR-001**: The workflow invokes four specialist skills in order. Rows: `US-ALTERNATIVE-DATA-PIPELINE-R001`, `US-ALTERNATIVE-DATA-PIPELINE-R001.1` to `.4`.
- **FR-002**: The workflow forbids trades from alt-data. Rows: `US-ALTERNATIVE-DATA-PIPELINE-R002`.
- **FR-003**: The workflow has four failure recovery cases. Rows: `US-ALTERNATIVE-DATA-PIPELINE-R003`, `US-ALTERNATIVE-DATA-PIPELINE-R003.1` to `.4`.
- **FR-004**: The workflow declares specialist_ids and execution_mode. Rows: `US-ALTERNATIVE-DATA-PIPELINE-R004`.

## Success Criteria

- **SC-001**: The workflow calls web-search, web-crawler, quant-data-ingest, data-quality-auditor in order. Rows: `US-ALTERNATIVE-DATA-PIPELINE-R001.1` through `.4`.
- **SC-002**: The output section forbids trades. Rows: `US-ALTERNATIVE-DATA-PIPELINE-R002`.
- **SC-003**: All four failure recovery cases are present. Rows: `US-ALTERNATIVE-DATA-PIPELINE-R003.1` through `.4`.

## Assumptions

- The quant-workflow-orchestrator agent is available to run this workflow.
- All four specialist skills are installed: web-search, web-crawler, quant-data-ingest, data-quality-auditor.
- Market data is accessible through web-search and web-crawler.
- The arbora graph_orchestrate interface is available for parallel execution.

## Why a new spec

No spec owns the alternative-data-pipeline workflow that ingests non-traditional market-data signals from web and news sources.

## Scope and interfaces

In scope: the alternative-data-pipeline workflow skill and its four composed specialist skills.

Out of scope: the individual specialist skills, the web-crawler implementation, the quant-data-ingest normalization engine, and live-trade execution systems.
