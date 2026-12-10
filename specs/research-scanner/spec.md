# US-RESEARCH-SCANNER — Discover and ingest research papers via ScholarX and PulseLink

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `RESEARCH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/research-scanner/`
Part: skills.library — Skill library
Depends-on: scholarx MCP, PulseLink MCP, graph_query, graph_write.
Code: `tests/test_research_scanner.py`

## User Scanners & Testing

### User Story 1 - Agentic research paper discovery with relevance scoring and KG ingestion (Priority: P1)

A researcher needs an agentic research paper discovery pipeline: extract focus topics from the Knowledge Graph, dynamically build a relevance taxonomy, fetch daily papers via scholarx MCP, sweep web/social sources via PulseLink, score locally, and ingest the most valuable items.

**Acceptance Scanners**.

1. **Given** a research focus, ** When** the researcher loads research-scanner, ** Then** it queries the KG for focus topics (mcp_meristem-kg_kg_query, at least one concept row returns), fetches recent papers (scholarx get_recent_papers, papers.json has count > 0), optionally sweeps web/social sources (pulse_status() reports source ready, pulse_search returns results), scores locally, and ingests the best via graph_write.

## User Scanners & Testing

### Failure Recovery

- KG query returns empty: graph is not ingested, fix ingestion and retry.
- scholarx fetch fails: retry with different query terms.
- PulseLink source not ready: wait or choose different source.

## Requirements

- **FR-001**: The workflow invokes three discovery phases. Rows: `US-RESEARCH-SCANNER-R001`, `US-RESEARCH-SCANNER-R001.1` to `.3`.
- **FR-002**: The workflow enforces at least one concept row from KG query. Rows: `US-RESEARCH-SCANNER-R002`.
- **FR-003**: The workflow scores papers locally before ingestion. Rows: `US-RESEARCH-SCANNER-R003`.

## Success Criteria

- **SC-001**: The workflow queries KG, fetches papers, optionally sweeps web, scores, and ingests. Rows: `US-RESEARCH-SCANNER-R001.1` through `.3`.
- **SC-002**: At least one concept row is returned from KG query. Rows: `US-RESEARCH-SCANNER-R002`.

## Assumptions

- scholarx MCP and PulseLink MCP are accessible.
- graph_query and graph_write are accessible.

## Why a new spec

No spec owns the research-scanner skill that discovers and ingests research papers.

## Scope and interfaces

In scope: the research-scanner skill and its three discovery phases.

Out of scope: the individual papers, the scholarx MCP, the PulseLink MCP, and the Knowledge Graph.
