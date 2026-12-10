# US-AI-RESEARCH-SURVEY — Comprehensive AI research survey with paper search and data science

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `RESEARCH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/ai-research-survey/`
Part: skills.library — Skill library
Depends-on: search-agent, analyzer-agent, synthesizer-agent (specialist agents with tools).
Code: `tests/test_ai_research_survey.py`

## User Scanners & Testing

### User Story 1 - Search AI papers, analyze with data science, synthesize, and persist to KG (Priority: P1)

A research coordinator needs to run a comprehensive AI research survey: search recent agent papers via ScholarX, analyze with data science capabilities, synthesize findings, and persist results to the Knowledge Graph.

**Acceptance Scanners**.

1. **Given** an AI research topic, ** When** the coordinator loads ai-research-survey, ** Then** it searches recent agent papers (search-agent with sx_search, returns papers with titles and years), profiles sample data (analyzer-agent with describe_dataset, reports features and row count), searches for reasoning papers (distinct from Step 0 results), and persists results (synthesizer-agent with graph_write, graph_query returns new nodes with metadata).

## Edge Cases

- Paper search returns empty: retry with different query terms.
- Dataset profiling fails: check dataset path and retry.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes four steps across three specialist agents in parallel mode. Rows: `US-AI-RESEARCH-SURVEY-R001`, `US-AI-RESEARCH-SURVEY-R001.1` to `.4`.
- **FR-002**: The workflow enforces distinct paper results across searches. Rows: `US-AI-RESEARCH-SURVEY-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-AI-RESEARCH-SURVEY-R003`.

## Success Criteria

- **SC-001**: The workflow searches, profiles, synthesizes, and persists. Rows: `US-AI-RESEARCH-SURVEY-R001.1` through `.4`.
- **SC-002**: Paper searches return distinct results. Rows: `US-AI-RESEARCH-SURVEY-R002`.

## Assumptions

- The research-coordinator agent is available.
- ScholarX MCP, graph_query, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the ai-research-survey skill that performs comprehensive AI research surveys.

## Scope and interfaces

In scope: the ai-research-survey skill and its four steps across three specialist agents.

Out of scope: the individual papers, the ScholarX MCP, and the Knowledge Graph.
