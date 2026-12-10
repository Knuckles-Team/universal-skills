# US-PAPER-SCAN — Parallel paper scan with topic extraction, scoring, and ingestion

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `RESEARCH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/paper-scan/`
Part: skills.library — Skill library
Depends-on: search-agent, analyzer-agent, synthesizer-agent, ingestor-agent (specialist agents with tools).
Code: `tests/test_paper_scan.py`

## User Scanners & Testing

### User Story 1 - Extract topics, fetch daily papers, score, download, and persist (Priority: P1)

A research coordinator needs a parallel paper scan workflow: extract topics from the KG, fetch daily papers via ScholarX, score papers for relevance, download top papers, and persist results.

**Acceptance Scanners**.

1. **Given** a research focus, ** When** the coordinator loads paper-scan, ** Then** it extracts topics (search-agent with sx_search and graph_query, returns relevance taxonomy), fetches daily papers (analyzer-agent with scholarx-paper-search/scholarx MCP using taxonomy, paper list non-empty), scores papers (analyzer-agent with graph_analyze, each paper has a relevance score), downloads top papers (ingestor-agent with kg_graph_ingest, downloads appear in graph_query), and persists (synthesizer-agent with graph_write, graph_query returns new nodes).

## Edge Cases

- Topic extraction fails: retry with different search terms.
- Paper fetch returns empty: retry with different taxonomy.
- Download fails: check paper URL and retry.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents in parallel mode. Rows: `US-PAPER-SCAN-R001`, `US-PAPER-SCAN-R001.1` to `.5`.
- **FR-002**: The workflow assigns a relevance score to each paper. Rows: `US-PAPER-SCAN-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-PAPER-SCAN-R003`.

## Success Criteria

- **SC-001**: The workflow extracts topics, fetches, scores, downloads, and persists. Rows: `US-PAPER-SCAN-R001.1` through `.5`.
- **SC-002**: Each paper has a relevance score. Rows: `US-PAPER-SCAN-R002`.

## Assumptions

- The research-coordinator agent is available.
- ScholarX MCP and KG ingest tools are accessible.

## Why a new spec

No spec owns the paper-scan skill that performs parallel paper scanning with scoring and ingestion.

## Scope and interfaces

In scope: the paper-scan skill and its five steps across four specialist agents.

Out of scope: the individual papers, the ScholarX MCP, and the Knowledge Graph.
