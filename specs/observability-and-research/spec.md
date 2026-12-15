# US-OBSERVABILITY-AND-RESEARCH — Combined observability check with research discovery

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `RESEARCH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/observability-and-research/`
Depends-on: search-agent, analyzer-agent, synthesizer-agent (specialist agents with tools).
Code: `tests/test_observability_and_research.py`

## User Scanners & Testing

### User Story 1 - Validate tracing-service health while searching for research papers (Priority: P1)

A research coordinator needs a combined observability check with research discovery: validate the tracing service is healthy while concurrently searching for papers on agent observability.

**Acceptance Scanners**.

1. **Given** an observability check request, ** When** the coordinator loads observability-and-research, ** Then** it inventories the tracing service (search-agent with langfuse-mcp: health, score, dataset returned), searches for papers (search-agent with sx_search on scholarx MCP for LLM observability, returns paper entries), lists tracing-service projects (search-agent with langfuse-mcp, project is non-empty), and persists results (synthesizer-agent with graph_write, graph_query returns new nodes).

## Edge Cases

- Tracing-service health check fails: retry with different endpoint.
- Paper search returns empty: retry with different query.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes four steps across three specialist agents in parallel mode. Rows: `US-OBSERVABILITY-AND-RESEARCH-R001`, `US-OBSERVABILITY-AND-RESEARCH-R001.1` to `.4`.
- **FR-002**: The workflow validates tracing-service health, score, and datasets. Rows: `US-OBSERVABILITY-AND-RESEARCH-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-OBSERVABILITY-AND-RESEARCH-R003`.

## Success Criteria

- **SC-001**: The workflow checks the tracing service, searches papers, lists projects, and persists. Rows: `US-OBSERVABILITY-AND-RESEARCH-R001.1` through `.4`.
- **SC-002**: Tracing-service health/score/datasets are all validated. Rows: `US-OBSERVABILITY-AND-RESEARCH-R002`.

## Assumptions

- The research-coordinator agent is available.
- The tracing MCP and ScholarX MCP are accessible.

## Why a new spec

No spec owns the observability-and-research skill that combines tracing-service health checks with research discovery.

## Scope and interfaces

In scope: the observability-and-research skill and its four steps across three specialist agents.

Out of scope: the individual tracing-service health checks, the paper search results, and the Knowledge Graph.
