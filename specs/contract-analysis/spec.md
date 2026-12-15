# US-CONTRACT-ANALYSIS — Automated contract analysis pipeline

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/contract-review/`
Depends-on: document-parser, clause-extractor, legal-research-agent, compliance-checker, report-generator (specialist agents with tools).
Code: `tests/test_contract_review.py`

## User Scenarios & Testing

### User Story 1 - Parse, extract, check precedent, validate compliance, generate report (Priority: P1)

A legal compliance coordinator needs an automated contract analysis pipeline: parse → extract clauses → check precedent → validate compliance → generate report with recommendations.

**Acceptance Scenarios**.

1. **Given** a contract PDF/DOCX, **When** the coordinator loads contract-review, **Then** it parses the document (document_parser, document_tools, returns section headings/numbered clauses/definitions), extracts and classifies clauses (clause_extractor, graph_analyze, each clause carries HIGH/MEDIUM/LOW risk label), checks precedent (legal_research_agent, graph_query/sx_search, cites KG nodes or search results), validates against applicable law (compliance_checker, graph_query against FederalStatute/StateStatute/MunicipalCode, returns compliance checklist with pass/fail per requirement), and generates the review report (report_generator, graph_write/document_tools, graph_query returns Contract node with hasClause edges and 0.0-1.0 risk score).

## Edge Cases

- Document parsing fails: retry with different parser.
- No precedent found: note as assumption.
- Compliance validation fails: list non-compliant requirements.

## Requirements

- **FR-001**: The workflow invokes five steps across five specialist agents. Rows: `US-CONTRACT-ANALYSIS-R001`, `US-CONTRACT-ANALYSIS-R001.1` to `.5`.
- **FR-002**: The workflow enforces risk labeling for each clause. Rows: `US-CONTRACT-ANALYSIS-R002`.
- **FR-003**: The workflow generates a 0.0-1.0 risk score. Rows: `US-CONTRACT-ANALYSIS-R003`.

## Success Criteria

- **SC-001**: The workflow parses, extracts, checks precedent, validates, and reports. Rows: `US-CONTRACT-ANALYSIS-R001.1` through `.5`.
- **SC-002**: Every clause carries a HIGH/MEDIUM/LOW risk label. Rows: `US-CONTRACT-ANALYSIS-R002`.

## Assumptions

- The legal_compliance_coordinator agent is available.
- document_tools, graph_analyze, graph_query, graph_write, sx_search are accessible.

## Why a new spec

No spec owns the contract-review workflow that performs automated contract analysis.

## Scope and interfaces

In scope: the contract-review workflow skill and its five steps across five specialist agents.

Out of scope: the individual contract documents, the legal research database, and the graph database.
