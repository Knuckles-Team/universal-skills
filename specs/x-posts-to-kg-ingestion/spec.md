# US-X-POSTS-TO-KG-INGESTION — Search X posts and ingest into Knowledge Graph

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SOCIAL-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/x-posts-to-kg-ingestion/`
Part: skills.library — Skill library
Depends-on: x_search, browse_x_post, UniversalKnowledgeClassifier, XIngestionBridge, graph_query, graph_write (tools).
Code: `tests/test_x_posts_to_kg_ingestion.py`

## User Scenarios & Testing

### User Story 1 - Search X posts and ingest with classification and tiered memory (Priority: P1)

A knowledge orchestrator needs to search X (formerly Twitter) posts, threads, and articles via the xAI Responses API and ingest them into the Knowledge Graph with automatic classification, tiered memory, and self-evolution awareness.

**Acceptance Scenarios**.

1. **Given** a search query, **When** the orchestrator loads x-posts-to-kg-ingestion, ** Then** it searches X posts (x_search or browse_x_post via xAI Responses API grok-4.3, returns post data with author metadata, engagement stats, and extracted concepts), classifies each post (UniversalKnowledgeClassifier, assigns critical/high/standard/ephemeral tier), ingests into KG via XIngestionBridge (SocialPostNode per post with tiered decay, EvolutionCandidateNode for critical/high), and persists with graph_query/graph_write (graph_query returns persisted SocialPostNode and EvolutionCandidateNode records).

### User Story 2 - Enforce tiered memory decay (Priority: P1)

The workflow enforces tiered memory: critical/high → permanent, standard → decays, ephemeral → fast decay.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads the Architecture section, **Then** it finds the explicit tiered memory decay model (critical/high → permanent, standard → decays, ephemeral → fast decay).

## Edge Cases

- X search fails: retry with different query terms.
- Classification fails: default to standard tier.
- KG ingestion fails: retry with different node type.

## Requirements

- **FR-001**: The workflow invokes three main steps: search, classify, ingest. Rows: `US-X-POSTS-TO-KG-INGESTION-R001`, `US-X-POSTS-TO-KG-INGESTION-R001.1` to `.3`.
- **FR-002**: The workflow enforces tiered memory decay model. Rows: `US-X-POSTS-TO-KG-INGESTION-R002`.
- **FR-003**: The workflow supports tweets, threads, and X Articles. Rows: `US-X-POSTS-TO-KG-INGESTION-R003`.

## Success Criteria

- **SC-001**: The workflow searches, classifies, and ingests posts. Rows: `US-X-POSTS-TO-KG-INGESTION-R001.1` through `.3`.
- **SC-002**: Tiered memory is applied (critical/high → permanent, standard → decays, ephemeral → fast decay). Rows: `US-X-POSTS-TO-KG-INGESTION-R002`.

## Assumptions

- xAI Responses API (grok-4.3) is accessible for X search.
- UniversalKnowledgeClassifier and XIngestionBridge are available.

## Why a new spec

No spec owns the x-posts-to-kg-ingestion skill that searches X posts and ingests them into the Knowledge Graph.

## Scope and interfaces

In scope: the x-posts-to-kg-ingestion skill and its three main steps.

Out of scope: the individual X posts, the xAI Responses API, the classifier, and the graph database.
