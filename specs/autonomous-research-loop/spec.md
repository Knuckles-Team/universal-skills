# US-AUTONOMOUS-RESEARCH-LOOP — Run one propose-only golden loop cycle over the KG

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `AGENT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/autonomous-research-loop/`
Part: skills.library — Skill library
Depends-on: Arbora MCP (graph_orchestrate), KG, UniversalKnowledgeClassifier.
Code: `tests/test_autonomous_research_loop.py`

## User Scenarios & Testing

### User Story 1 - Run propose-only golden loop: intake, acquire, resolve, distil, synthesize (Priority: P1)

An operator needs to run one propose-only self-evolution "golden loop" cycle over the Knowledge Graph: intake unresolved topics → acquire related sources → resolve (ADDRESSES/ADDRESSED_BY edges) → optional distil spec drafts → synthesize team proposal. Never auto-merges or executes anything.

**Acceptance Scenarios**.

1. **Given** a KG to evolve, **When** the operator loads autonomous-research-loop, ** Then** it runs one golden loop cycle via graph_orchestrate(action="golden_loop", max_topics=5) (intake unresolved topics, acquire semantically related sources via KG vector search, resolve by writing ADDRESSES/ADDRESSED_BY edges, optional distil to .specify/specs/kg-distilled/ drafts, synthesize TeamSpec/AgentSpec proposal persisted to KG), and every artifact is a draft/proposal for human review (no code execution, no PR merge, no edits outside .specify/ drafts and KG proposal nodes).

## Edge Cases

- No unresolved topics: report and exit.
- Vector search returns no sources: note and continue.
- Distil fails (KG_GOLDEN_DISTILL not set): skip distillation.

## Requirements

- **FR-001**: The workflow invokes five loop phases. Rows: `US-AUTONOMOUS-RESEARCH-LOOP-R001`, `US-AUTONOMOUS-RESEARCH-LOOP-R001.1` to `.9`.
- **FR-002**: The workflow enforces propose-only guarantee (no auto-merge, no code execution). Rows: `US-AUTONOMOUS-RESEARCH-LOOP-R002`.
- **FR-003**: The workflow resolves topics via ADDRESSES/ADDRESSED_BY edges. Rows: `US-AUTONOMOUS-RESEARCH-LOOP-R003`.

## Success Criteria

- **SC-001**: The workflow does intake, acquire, resolve, distil, and synthesize. Rows: `US-AUTONOMOUS-RESEARCH-LOOP-R001.1` through `.9`.
- **SC-002**: Propose-only guarantee is enforced (no code execution, no PR merge). Rows: `US-AUTONOMOUS-RESEARCH-LOOP-R002`.

## Assumptions

- Arbora MCP graph_orchestrate tool is accessible.
- The KG is accessible with unresolved topics.

## Why a new spec

No spec owns the autonomous-research-loop skill that runs propose-only golden loop cycles over the KG.

## Scope and interfaces

In scope: the autonomous-research-loop skill and its five loop phases.

Out of scope: the individual KG topics, the Arbora MCP server, and the spec drafts.
