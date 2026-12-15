# US-STRATEGY-CODE-INSPECTION — Audit strategy scripts for lookahead bias and leakage

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/strategy-code-review/`
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_strategy_code_review.py`

## User Scenarios & Testing

### User Story 1 - Audit strategy scripts for lookahead bias and leakage (Priority: P1)

A quant analyst needs to load strategy script files, audit logic for lookahead bias, check index variables for leaks, and generate quality reviews.

**Acceptance Scenarios**.

1. **Given** strategy script files, **When** the quant-analyst loads strategy-code-review, **Then** it parses the strategy files (data-fetcher, graph_query/sx_search, returns AST with methods/properties), audits logic for lookahead bias and divide-by-zero (compute-engine, graph_analyze, returns logic-anomaly-records even if empty), tests for information leakage and bad indexing (risk-assessor, returns verdict per finding), compiles the review (report-generator, graph_write/document_tools, returns strategy-review-dashboard), and persists with graph_write.

### User Story 2 - Enforce per-finding verdict (Priority: P1)

The workflow must return a verdict for every finding in the information leakage test.

**Acceptance Scenarios**.

1. **Given** the information leakage results, **When** the test reads the Steps, **Then** it finds the explicit "has a verdict per finding" requirement.

## Edge Cases

- AST parsing fails: retry with different parser.
- No anomalies found: report empty logic-anomaly-records.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-STRATEGY-CODE-INSPECTION-R001`, `US-STRATEGY-CODE-INSPECTION-R001.1` to `.5`.
- **FR-002**: The workflow enforces per-finding verdicts. Rows: `US-STRATEGY-CODE-INSPECTION-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-STRATEGY-CODE-INSPECTION-R003`.

## Success Criteria

- **SC-001**: The workflow parses, audits, tests, compiles, and persists. Rows: `US-STRATEGY-CODE-INSPECTION-R001.1` through `.5`.
- **SC-002**: Every finding has a verdict. Rows: `US-STRATEGY-CODE-INSPECTION-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the strategy-code-review workflow that audits strategy scripts for lookahead bias.

## Scope and interfaces

In scope: the strategy-code-review workflow skill and its five steps across four specialist agents.

Out of scope: the individual strategy scripts, the AST parser, and the graph database.
