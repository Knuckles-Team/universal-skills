# US-LEGAL-COMPLIANCE — Legal compliance review including statute research and compliance validation

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/legal-compliance/`
Part: skills.library — Skill library
Depends-on: legal-research-agent, contract-analyzer, compliance-checker (specialist agents with tools).
Code: `tests/test_legal_compliance.py`

## User Scenarios & Testing

### User Story 1 - Research law, analyze contracts, validate compliance (Priority: P1)

A legal compliance coordinator needs to coordinate legal compliance review including statute research, regulatory tracking, and compliance validation against the KG ontology_legal.ttl.

**Acceptance Scenarios**.

1. **Given** a compliance matter, **When** the coordinator loads legal-compliance, **Then** it researches law (legal_research_agent, graph_search/graph_query/sx_search, returns relevant statutes and precedents with citations), analyzes contracts (contract_analyzer, document_tools/graph_analyze, extracted clauses and risk factors listed), validates compliance (compliance_checker, graph_query against FederalStatute/StateStatute/MunicipalCode, non-compliance flags listed), persists findings (graph_write as LegalMatter/CaseLaw/RegulatoryFiling nodes linked by governedByStatute, graph_query returns LegalMatter node), and escalates binding determinations to a human with a summary report (report states recommendations, no final decision made automatically).

### User Story 2 - Enforce human escalation (Priority: P1)

The workflow must escalate binding determinations on the LegalMatter to a human — no final decision is made automatically.

**Acceptance Scenarios**.

1. **Given** the compliance findings, **When** the test reads the workflow, **Then** it finds the explicit "escalate to human" and "no final decision automatically" requirements.

## Edge Cases

- Legal research returns no results: try different search terms.
- Contract analysis fails: check document format and retry.
- Compliance validation fails: list non-compliant requirements.

## Requirements

- **FR-001**: The workflow invokes five steps across three specialist agents. Rows: `US-LEGAL-COMPLIANCE-R001`, `US-LEGAL-COMPLIANCE-R001.1` to `.5`.
- **FR-002**: The workflow enforces human escalation for binding determinations. Rows: `US-LEGAL-COMPLIANCE-R002`.
- **FR-003**: The workflow persists findings to the KG. Rows: `US-LEGAL-COMPLIANCE-R003`.

## Success Criteria

- **SC-001**: The workflow researches, analyzes, validates, persists, and escalates. Rows: `US-LEGAL-COMPLIANCE-R001.1` through `.5`.
- **SC-002**: Binding determinations are escalated to a human. Rows: `US-LEGAL-COMPLIANCE-R002`.

## Assumptions

- The legal_compliance_coordinator agent is available.
- graph_search, graph_query, graph_analyze, graph_write, sx_search are accessible.

## Why a new spec

No spec owns the legal-compliance workflow that coordinates legal compliance review.

## Scope and interfaces

In scope: the legal-compliance workflow skill and its five steps across three specialist agents.

Out of scope: the individual statutes, contracts, the legal research database, and the graph database.
