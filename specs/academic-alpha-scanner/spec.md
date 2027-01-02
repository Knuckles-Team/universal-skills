# US-ACADEMIC-ALPHA-SCANNER — Academic alpha factor research workflow

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `MERISTEM-ORCH-R001`.

## Delivery mapping

Component: `universal_skills/skills/academic-alpha-scanner/`
Depends-on: scholarx-operations, citation-auditor, factor-hypothesis-extractor, quant-data-ingest, qlib-backtester (all atomic skills).
Code: `tests/test_academic_alpha_scanner.py`

## User Scenarios & Testing

### User Story 1 - Screen academic alpha factors from evidence-linked research (Priority: P1)

A quantitative researcher has a research question about a market factor. The workflow scans academic literature, audits the evidence, extracts comparable hypotheses, ingests market data, and backtests the candidates. The output is a screening report, not a live trade.

**Acceptance Scenarios**:

1. **Given** a research question, markets, asset universe, and date range, **When** the quant-research-orchestrator loads the academic-alpha-scanner skill, **Then** the workflow invokes scholarx-operations, citation-auditor, factor-hypothesis-extractor, quant-data-ingest, and qlib-backtester in order, and returns paper_source_packet, evidence_audit, candidate_factor_hypotheses, and backtest_report.

2. **Given** the workflow output, **When** the test reads the output section, **Then** it finds the prohibition "Do not place or recommend live trades" and the four output fields.

### User Story 2 - Audit evidence before extracting hypotheses (Priority: P1)

The workflow must not extract hypotheses from unevaluated papers. Evidence audit is a prerequisite.

The researcher needs audited evidence first, so no hypothesis rests on an unsupported claim.

**Acceptance Scenarios**:

1. **Given** a paper_source_packet with unevaluated claims, **When** citation-auditor runs, **Then** evidence_audit has a supported or unsupported verdict for every cited claim.
2. **Given** evidence_audit with unsupported verdicts, **When** factor-hypothesis-extractor runs, **Then** it drops unsupported papers and only extracts hypotheses from supported ones.

### User Story 3 - Recover from common failures gracefully (Priority: P2)

The workflow declares failure recovery cases. Each recovery is a concrete action (not just "retry").

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:

1. **Given** paper_source_packet is empty, **When** the workflow detects this, **Then** it widens the date range or drops source filters and re-invokes scholarx-operations.
2. **Given** evidence_audit rejected claims, **When** hypotheses lack evidence links, **Then** it drops unsupported papers and re-invokes factor-hypothesis-extractor on the audited subset.
3. **Given** quant-data-ingest could not resolve some instruments, **When** the dataset misses the requested universe, **Then** it corrects the ticker list and re-runs Step 3 for missing instruments only.
4. **Given** normalized_market_dataset has gaps, **When** backtest fails to start, **Then** it re-ingests with the correct frequency and confirms the report lists the new date coverage.

### User Story 4 - Run as a sequential DAG with arbora offload (Priority: P2)

The workflow declares specialist_ids and execution_mode: sequential. The Execution section states how to run under arbora or natively.

The person who runs it needs a declared step order with or without arbora, so results do not depend on where it runs.

**Acceptance Scenarios**:

1. **Given** the academic-alpha-scanner skill, **When** arbora is reachable, **Then** the Execution section states to offload via `graph_orchestrate action=execute_workflow`.
2. **Given** arbora is not reachable, **When** the workflow runs natively, **Then** it executes Step 0 first, then Step 1 after Step 0, Step 2 after Step 1, Step 3 after Step 2, Step 4 after Step 3 — in strict sequential order.

## Edge Cases

- A paper_source_packet that is empty (no papers match filters): the recovery widens the search and re-invokes scholarx-operations.
- A normalized_market_dataset that has the wrong frequency: the recovery re-ingests with the correct frequency.
- A backtest_report that recommends a live trade: this violates the skill's output prohibition and should never occur.
- A specialist skill that is not installed: the workflow fails and reports the missing capability.

## Requirements

- **FR-001**: The workflow must invoke exactly five specialist skills in order. Rows: `US-ACADEMIC-ALPHA-SCANNER-R001`, `US-ACADEMIC-ALPHA-SCANNER-R001.1`, `US-ACADEMIC-ALPHA-SCANNER-R001.2`, `US-ACADEMIC-ALPHA-SCANNER-R001.3`, `US-ACADEMIC-ALPHA-SCANNER-R001.4`, `US-ACADEMIC-ALPHA-SCANNER-R001.5`.
- **FR-002**: The workflow must forbid live trades. Rows: `US-ACADEMIC-ALPHA-SCANNER-R002`.
- **FR-003**: The workflow must have four concrete failure recovery cases. Rows: `US-ACADEMIC-ALPHA-SCANNER-R003`, `US-ACADEMIC-ALPHA-SCANNER-R003.1`, `US-ACADEMIC-ALPHA-SCANNER-R003.2`, `US-ACADEMIC-ALPHA-SCANNER-R003.3`, `US-ACADEMIC-ALPHA-SCANNER-R003.4`.
- **FR-004**: The workflow must declare its specialist_ids and execution_mode. Rows: `US-ACADEMIC-ALPHA-SCANNER-R004`.

## Success Criteria

- **SC-001**: The workflow invokes all five specialist skills in the correct order. Rows: `US-ACADEMIC-ALPHA-SCANNER-R001.1` through `.5`.
- **SC-002**: The output section forbids live trades. Rows: `US-ACADEMIC-ALPHA-SCANNER-R002`.
- **SC-003**: All four failure recovery cases are present with concrete actions. Rows: `US-ACADEMIC-ALPHA-SCANNER-R003.1` through `.4`.

## Assumptions

- The quant-research-orchestrator agent is available to run this workflow.
- All five specialist skills are installed: scholarx-operations, citation-auditor, factor-hypothesis-extractor, quant-data-ingest, qlib-backtester.
- The arbora graph_orchestrate interface is available for parallel execution.
- Market data is accessible through quant-data-ingest.
- ScholarX academic search is available through scholarx-operations.

## Why a new spec

The search covered `specs/` of this repository. `US-CONTENT` owns the catalog content convention. `US-BUSINESS-ROLES` owns business workflow skills. No spec owns the academic-alpha-scanner workflow that screens academic alpha factors from evidence-linked research.

## Scope and interfaces

In scope: the academic-alpha-scanner workflow skill and its five composed specialist skills.

Out of scope: the individual specialist skills (their specs are owned by their respective domains), the ScholarX search engine, the quant-data-ingest data provider, and any live-trade execution system. Each belongs to its owner.
