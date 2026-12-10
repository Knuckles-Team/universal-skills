# US-RESEARCH-SCANNER-WORKFLOW — Discover research papers with ScholarX and bulk ingest into KG

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/research-scanner-workflow/`
Part: skills.library — Skill library
Depends-on: scanner-agent, builder-agent, validator-agent, publisher-agent (specialist agents with tools).
Code: `tests/test_research_scanner_workflow.py`

## User Scanners & Testing

### User Story 1 - Search papers, download, ingest into KG, and persist (Priority: P1)

A dev-ops engineer needs to discover research papers using ScholarX, download them, bulk ingest into the Arbora Knowledge Graph, and persist results.

**Acceptance Scanners**.

1. **Given** a research focus, ** When** the engineer loads research-scanner-workflow, ** Then** it collects parameters from the user (query, lookback days, target sources, max results), searches papers (builder-agent with scholarx_search action=search, results list matches requested sources and lookback window), submits paper IDs for download (builder-agent with scholarx_download_papers, queue status shows every ID as downloaded), ingests PDFs into KG (publisher-agent with mcp_arbora_graph_ingest action=ingest, ingest result reports documents added), shows research summary (present-research-summary output, each ingested paper appears), and persists with graph_write (graph_query returns new nodes linked to existing entities).

## Edge Cases

- Search returns empty: retry with different query.
- Download fails: retry with different paper ID.
- Ingest fails: check PDF format and retry.

## Requirements

- **FR-001**: The workflow invokes six steps across four specialist agents in parallel mode. Rows: `US-RESEARCH-SCANNER-WORKFLOW-R001`, `US-RESEARCH-SCANNER-WORKFLOW-R001.1` to `.6`.
- **FR-002**: The workflow enforces four parameters before searching. Rows: `US-RESEARCH-SCANNER-WORKFLOW-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-RESEARCH-SCANNER-WORKFLOW-R003`.

## Success Criteria

- **SC-001**: The workflow collects, searches, downloads, ingests, shows, and persists. Rows: `US-RESEARCH-SCANNER-WORKFLOW-R001.1` through `.6`.
- **SC-002**: Four parameters are collected before searching. Rows: `US-RESEARCH-SCANNER-WORKFLOW-R002`.

## Assumptions

- The dev-ops-engineer agent is available.
- ScholarX MCP and KG ingest tools are accessible.

## Why a new spec

No spec owns the research-scanner-workflow skill that discovers and bulk ingests research papers.

## Scope and interfaces

In scope: the research-scanner-workflow skill and its six steps across four specialist agents.

Out of scope: the individual papers, the ScholarX MCP, and the Knowledge Graph.
