# US-CONFLUENCE-KNOWLEDGE-INGESTER — Fetch Confluence pages and ingest into KG

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/confluence-knowledge-ingester/`
Part: skills.library — Skill library
Depends-on: intake-agent, processor-agent, validator-agent (specialist agents with tools).
Code: `tests/test_confluence_knowledge_ingester.py`

## User Scenarios & Testing

### User Story 1 - Fetch Confluence page, save as markdown, ingest to KG (Priority: P1)

An operations coordinator needs to fetch a Confluence wiki page, save it locally as a standard markdown file, and pre-stage the artifact for seamless Knowledge Graph ingestion.

**Acceptance Scenarios**.

1. **Given** a Confluence page (by ID or space key/title), **When** the coordinator loads confluence-knowledge-ingester, **Then** it fetches the page (atlassian_confluence_page, returns confluence_page_data with title and non-empty body), presents the page summary to the user and asks for a save path (save_path is a writable workspace path whose parent exists per ls), writes markdown to save_path and ingests with mcp_arbora_graph_ingest (file exists and ingestion_job_status reports success), and persists typed nodes and edges (graph_query returns new page node with source link).

## Edge Cases

- Page not found: retry with different ID or space key.
- Save path invalid: ask user for a valid path.
- Ingestion fails: retry with different parameters.

## Requirements

- **FR-001**: The workflow invokes four steps across three specialist agents. Rows: `US-CONFLUENCE-KNOWLEDGE-INGESTER-R001`, `US-CONFLUENCE-KNOWLEDGE-INGESTER-R001.1` to `.4`.
- **FR-002**: The workflow enforces save path validation. Rows: `US-CONFLUENCE-KNOWLEDGE-INGESTER-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-CONFLUENCE-KNOWLEDGE-INGESTER-R003`.

## Success Criteria

- **SC-001**: The workflow fetches, saves, ingests, and persists. Rows: `US-CONFLUENCE-KNOWLEDGE-INGESTER-R001.1` through `.4`.
- **SC-002**: Save path is validated before writing. Rows: `US-CONFLUENCE-KNOWLEDGE-INGESTER-R002`.

## Assumptions

- The operations-coordinator agent is available.
- atlassian-agent (atlassian_confluence_page) and mcp_arbora_graph_ingest are accessible.

## Why a new spec

No spec owns the confluence-knowledge-ingester workflow that fetches Confluence pages and ingests them into the KG.

## Scope and interfaces

In scope: the confluence-knowledge-ingester workflow skill and its four steps across three specialist agents.

Out of scope: the individual Confluence pages, the atlassian-agent, and the graph database.
