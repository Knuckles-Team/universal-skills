# US-SKILL-GRAPH-BUILDER — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. The task number and the row ID are required.

- [ ] T001 [US1] US-SKILL-GRAPH-BUILDER-R001 Build a standard graph from any source (rollup).
- [ ] T002 [P] [US1] US-SKILL-GRAPH-BUILDER-R001.1 Enforce the graph name.
- [ ] T003 [P] [US1] US-SKILL-GRAPH-BUILDER-R001.2 Classify the sources.
- [ ] T004 [P] [US1] US-SKILL-GRAPH-BUILDER-R001.3 Flatten the corpus.
- [ ] T005 [P] [US1] US-SKILL-GRAPH-BUILDER-R001.4 Place the output in the graph collection.
- [ ] T005a [US1] US-SKILL-GRAPH-BUILDER-R001.5 Take an explicit graph name with no forced suffix.
- [ ] T006 [US1] US-SKILL-GRAPH-BUILDER-R002 Fetch web sources through the web-crawler skill (rollup).
- [ ] T007 [P] [US1] US-SKILL-GRAPH-BUILDER-R002.1 Run the crawler script.
- [ ] T008 [US1] US-SKILL-GRAPH-BUILDER-R002.2 Follow the served web operation.
- [ ] T009 [US2] US-SKILL-GRAPH-BUILDER-R004 Run on current owners only (rollup).
- [ ] T010 [US2] US-SKILL-GRAPH-BUILDER-R004.1 Move the pipeline into this repository.
- [ ] T011 [US2] US-SKILL-GRAPH-BUILDER-R004.2 Delete the daemon enrichment and the retired flags.
- [ ] T012 [US2] US-SKILL-GRAPH-BUILDER-R003 Record provenance and the ontology layer (rollup).
- [ ] T013 [US2] US-SKILL-GRAPH-BUILDER-R003.1 Write the provenance record.
- [ ] T014 [US3] US-SKILL-GRAPH-BUILDER-R003.2 Write the ontology module.
- [ ] T015 [US2] US-SKILL-GRAPH-BUILDER-R005 Export an engine subgraph with its typed properties (rollup).
- [ ] T016 [US2] US-SKILL-GRAPH-BUILDER-R005.1 The export manifest carries typed properties.
- [ ] T017 [US2] US-SKILL-GRAPH-BUILDER-R005.2 The round trip re-ingests without loss.
