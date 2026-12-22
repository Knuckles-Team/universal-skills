# US-SECOND-BRAIN-SYNC — Ingest personal corpus into the Knowledge Graph with provenance

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `RESEARCH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/second-brain-sync/`
Depends-on: graph_ingest (action=sync_second_brain), fact_extractor, EntityClaimExtractor, ClaimFlywheel.propose, ContradictionDetector.
Code: `tests/test_second_brain_sync.py`

## User Scanners & Testing

### User Story 1 - Turn notes/PDFs/git/web into a queryable epistemic second brain (Priority: P1)

A knowledge coordinator needs to turn a notes, PDF, git, and web corpus into a queryable epistemic second brain: ingest sources into the KG with provenance, extract atomic facts with evidence spans + confidence, extract typed entities/claims, run contradiction/gap/synergy analysis, then query with citations.

**Acceptance Scanners**.

1. **Given** a personal corpus (notes dir, Obsidian vault, PDFs, git repos, web pages), ** When** the coordinator loads second-brain-sync, ** Then** it ingests sources (graph_ingest action=sync_second_brain for notes/PDFs/repos/web), extracts atomic facts (fact_extractor: (subject)-[predicate]->(object) with evidence_span + confidence), extracts typed entities/claims (EntityClaimExtractor: ClaimNode / EntityNode), proposes claims via ClaimFlywheel.propose (graph_claims state=proposed), runs contradiction detection (ContradictionDetector vs existing graph content), and creates BeliefRevisionProposal (propose-only, never auto-resolved).

## Edge Cases

- Source ingest fails: check file format and retry.
- Fact extraction fails: try different extraction mode.
- Contradiction detection fails: note and continue with available facts.

## Requirements

- **FR-001**: The workflow invokes multi-source ingestion, fact extraction, claim extraction, and contradiction detection. Rows: `US-SECOND-BRAIN-SYNC-R001`, `US-SECOND-BRAIN-SYNC-R001.1` to `.5`.
- **FR-002**: The workflow enforces evidence spans and confidence on all extracted facts. Rows: `US-SECOND-BRAIN-SYNC-R002`.
- **FR-003**: The workflow never auto-resolves contradictions (propose-only). Rows: `US-SECOND-BRAIN-SYNC-R004`.
- **FR-004**: The skill handles errors. Rows: `US-SECOND-BRAIN-SYNC-R003`.

## Success Criteria

- **SC-001**: The workflow ingests sources, extracts facts, proposes claims, and detects contradictions. Rows: `US-SECOND-BRAIN-SYNC-R001.1` through `.5`.
- **SC-002**: All facts carry evidence spans and confidence. Rows: `US-SECOND-BRAIN-SYNC-R002`.

## Assumptions

- The arbora and meristem systems are accessible.
- Sources (notes dir, PDFs, git repos, web pages) are accessible.

## Why a new spec

No spec owns the second-brain-sync skill that turns personal corpora into queryable epistemic second brains.

## Scope and interfaces

In scope: the second-brain-sync skill and its ingestion/extraction/contradiction pipeline.

Out of scope: the individual sources, the graph_ingest tool, and the Knowledge Graph.
