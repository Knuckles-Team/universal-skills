# US-KNOWLEDGE-ASSIMILATION — Push-based knowledge assimilation from X, ScholarX, and GitHub

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `RESEARCH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/knowledge-assimilation/`
Part: skills.library — Skill library
Depends-on: scout (multi-source discovery), UniversalKnowledgeClassifier, comparative-analysis, sdd-implementer.
Code: `tests/test_knowledge_assimilation.py`

## User Scanners & Testing

### User Story 1 - Discover content, classify, ingest high-value items, trigger evolution (Priority: P1)

A knowledge coordinator needs a push-based knowledge assimilation engine: discover content from X, ScholarX, and GitHub; classify via UniversalKnowledgeClassifier; ingest high-value content (≥ 0.6 score) into the Knowledge Graph; trigger comparative-analysis and SDD generation when evolution potential is detected.

**Acceptance Scanners**.

1. **Given** a knowledge assimilation request, ** When** the coordinator loads knowledge-assimilation, ** Then** it scouts content (scout, parallel discovery from X/ScholarX/GitHub), classifies content (UniversalKnowledgeClassifier, score ≥ 0.6 = high evolution potential, < 0.6 = standard persist), ingests high-value items (knowledge-graph-ingest, persists to KG), runs comparative-analysis when evolution potential detected, triggers SDD generation when actionable gaps found, and logs EvolutionCycle in KG.

## Edge Cases

- Scout returns no content: report and exit.
- Classifier fails: default to standard persist.
- Comparative analysis finds no gaps: log EvolutionCycle and continue.

## Requirements

- **FR-001**: The workflow invokes multi-source discovery, classification, ingestion, and evolution. Rows: `US-KNOWLEDGE-ASSIMILATION-R001`, `US-KNOWLEDGE-ASSIMILATION-R001.1` to `.5`.
- **FR-002**: The workflow enforces UniversalKnowledgeClassifier scoring (≥ 0.6 = high evolution potential). Rows: `US-KNOWLEDGE-ASSIMILATION-R002`.
- **FR-003**: The workflow triggers comparative-analysis and SDD when gaps are found. Rows: `US-KNOWLEDGE-ASSIMILATION-R003`.

## Success Criteria

- **SC-001**: The workflow scouts, classifies, ingests, and triggers evolution. Rows: `US-KNOWLEDGE-ASSIMILATION-R001.1` through `.5`.
- **SC-002**: UniversalKnowledgeClassifier scores content (≥ 0.6 = high evolution potential). Rows: `US-KNOWLEDGE-ASSIMILATION-R002`.

## Assumptions

- The arbora and meristem systems are accessible.
- X, ScholarX, and GitHub sources are configured.

## Why a new spec

No spec owns the knowledge-assimilation skill that performs push-based knowledge assimilation.

## Scope and interfaces

In scope: the knowledge-assimilation skill and its multi-source discovery and evolution pipeline.

Out of scope: the individual content sources, the UniversalKnowledgeClassifier, and the comparative-analysis skill.
