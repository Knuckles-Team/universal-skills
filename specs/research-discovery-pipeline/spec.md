# US-RESEARCH-DISCOVERY-PIPELINE — Search papers, explore categories, download for offline analysis

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `RESEARCH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/research-discovery-pipeline/`
Part: skills.library — Skill library
Depends-on: search-agent, analyzer-agent, synthesizer-agent (specialist agents with tools).
Code: `tests/test_research_discovery_pipeline.py`

## User Scanners & Testing

### User Story 1 - List sources, search papers, get details, and persist to KG (Priority: P1)

A research coordinator needs to search for papers, explore categories, and download relevant publications for offline analysis: list available sources and categories, search for recent papers, get details on the most relevant paper, and persist results.

**Acceptance Scanners**.

1. **Given** a research topic, ** When** the coordinator loads research-discovery-pipeline, ** Then** it lists available sources (search-agent with sx_search and graph_query, source and categories non-empty), searches for recent papers (analyzer-agent with graph_analyze and sx_storage, returns paper list with titles and identifiers), gets details on the most relevant paper (analyzer-agent with graph_analyze and document_tools, abstract and author present), and persists results (synthesizer-agent with graph_write, graph_query returns new nodes linked to existing entities).

## Edge Cases

- Source list empty: retry with different search.
- Paper search returns empty: retry with different topic.
- Details fetch fails: check paper ID and retry.

## Requirements

- **FR-001**: The workflow invokes four steps across three specialist agents in parallel mode. Rows: `US-RESEARCH-DISCOVERY-PIPELINE-R001`, `US-RESEARCH-DISCOVERY-PIPELINE-R001.1` to `.4`.
- **FR-002**: The workflow enforces non-empty source and category lists. Rows: `US-RESEARCH-DISCOVERY-PIPELINE-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-RESEARCH-DISCOVERY-PIPELINE-R003`.

## Success Criteria

- **SC-001**: The workflow lists sources, searches, gets details, and persists. Rows: `US-RESEARCH-DISCOVERY-PIPELINE-R001.1` through `.4`.
- **SC-002**: Source and category lists are non-empty. Rows: `US-RESEARCH-DISCOVERY-PIPELINE-R002`.

## Assumptions

- The research-coordinator agent is available.
- ScholarX and graph tools are accessible.

## Why a new spec

No spec owns the research-discovery-pipeline skill that searches and downloads research papers.

## Scope and interfaces

In scope: the research-discovery-pipeline skill and its four steps across three specialist agents.

Out of scope: the individual paper sources, the ScholarX MCP, and the Knowledge Graph.
