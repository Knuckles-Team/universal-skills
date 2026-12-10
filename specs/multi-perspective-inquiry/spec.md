# US-MULTI-PERSPECTIVE-INQUIRY — STORM multi-perspective research inquiry with contradiction mapping

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `RESEARCH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/multi-perspective-inquiry/`
Part: skills.library — Skill library
Depends-on: inquiry-agent (specialist agent with tools: research_artifact, graph_query).
Code: `tests/test_multi_perspective_inquiry.py`

## User Scanners & Testing

### User Story 1 - Run STORM multi-perspective inquiry and contradiction mapping (Priority: P1)

A research coordinator needs to run Stanford's STORM method: derive expert lenses, fan KG probes across their questions, map agreements/contradictions/blind-spots, and self-critique via the native research_artifact engine (action=inquire).

**Acceptance Scanners**.

1. **Given** a research topic, ** When** the coordinator loads multi-perspective-inquiry, ** Then** it calls research_artifact with action=inquire and topic=<topic> (inquiry_briefing contains perspectives, agreements, divergences, blind_spot, and peer_review), reads back with graph_query over research_inquiry/perspective/agreement/contradiction/blind_spot/peer_review nodes (frontier question appears as queued next loop), and the frontier question is submitted as the next research loop.

## Edge Cases

- research_artifact fails: retry with different topic phrasing.
- graph_query returns no nodes: check KG state and retry.
- Frontier question missing: ask user to refine.

## Requirements

- **FR-001**: The workflow invokes two steps across one specialist agent. Rows: `US-MULTI-PERSPECTIVE-INQUIRY-R001`, `US-MULTI-PERSPECTIVE-INQUIRY-R001.1` to `.2`.
- **FR-002**: The workflow enforces the STORM pipeline via research_artifact action=inquire. Rows: `US-MULTI-PERSPECTIVE-INQUIRY-R002`.
- **FR-003**: The workflow submits the frontier question as the next research loop. Rows: `US-MULTI-PERSPECTIVE-INQUIRY-R003`.

## Success Criteria

- **SC-001**: The workflow calls research_artifact and reads back inquiry results. Rows: `US-MULTI-PERSPECTIVE-INQUIRY-R001.1` through `.2`.
- **SC-002**: Frontier question is submitted as the next research loop. Rows: `US-MULTI-PERSPECTIVE-INQUIRY-R003`.

## Assumptions

- The research-coordinator agent is available.
- research_artifact (meristem) and graph_query are accessible.

## Why a new spec

No spec owns the multi-perspective-inquiry skill that runs STORM multi-perspective research inquiry.

## Scope and interfaces

In scope: the multi-perspective-inquiry skill and its two steps across one specialist agent.

Out of scope: the individual research topic, the research_artifact engine, and the Knowledge Graph.
