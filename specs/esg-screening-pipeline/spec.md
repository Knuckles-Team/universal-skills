# US-ESG-SCREENING-PIPELINE — Public ESG disclosure gathering and normalization

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `MERISTEM-ORCH-R001`.

## Delivery mapping

Component: `universal_skills/skills/esg-screening-pipeline/`
Depends-on: web-search, quant-data-ingest, data-quality-auditor (atomic skills).
Code: `tests/test_esg_screening_pipeline.py`

## User Scenarios & Testing

### User Story 1 - Assemble publicly disclosed ESG data (Priority: P1)

A researcher needs raw ESG disclosure data assembled for downstream screening. The workflow locates ESG reports and filings via web-search, normalizes them via quant-data-ingest, and audits quality via data-quality-auditor.

**Acceptance Scenarios**:.

1. **Given** a company universe and ESG disclosure categories, **When** the quant-workflow-orchestrator loads esg-screening-pipeline, **Then** it calls web-search, quant-data-ingest, and data-quality-auditor in sequential order, and returns normalized_esg_dataset and quality_report.

2. **Given** the workflow output, **When** the test reads the output section, **Then** it finds normalized_esg_dataset, quality_report, and the prohibition "Does not compute or assert a proprietary ESG score."

### User Story 2 - Enforce scope boundaries (Priority: P1)

This workflow only assembles disclosed data and audits quality. It does not compute a proprietary ESG score.

The researcher needs disclosed data only, so no computed score passes for a disclosure.

**Acceptance Scenarios**:.

1. **Given** a request to compute an ESG score, **When** the workflow encounters this, **Then** it declines, since the workflow outputs only the dataset and report.
2. **Given** any input configuration, **When** the workflow runs, **Then** the output contains only normalized_esg_dataset and quality_report.

### User Story 3 - Recover from data pipeline failures (Priority: P2)

The workflow declares three failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:.

1. **Given** a company has no disclosure (no public ESG report), **When** the workflow detects this, **Then** it records the gap in quality_report and does not infer values.
2. **Given** quality_report shows many rule failures (mismatched units/formats), **When** the workflow detects this, **Then** it fixes the normalization in quant-data-ingest and reruns the audit.
3. **Given** a scope creep request (compute ESG score), **When** the workflow encounters this, **Then** it declines the extra scope.

### User Story 4 - Run as a sequential DAG with arbora offload (Priority: P2)

The workflow declares execution_mode: sequential and specialist_ids.

The person who runs it needs a declared step order with or without arbora, so results do not depend on where it runs.

**Acceptance Scenarios**:.

1. **Given** arbora reachable, **When** the workflow runs, **Then** it offloads to `graph_orchestrate action=execute_workflow`.
2. **Given** arbora not reachable, **When** the workflow runs natively, **Then** Step 0 runs first, Step 1 after Step 0, Step 2 after Step 1 — in strict sequential order.

## Edge Cases

- A company has no public ESG report: the recovery records the gap and does not infer.
- Source packets used mismatched units or formats: the recovery fixes normalization and reruns audit.
- A scope creep request (compute score): the recovery declines the extra scope.

## Requirements

- **FR-001**: The workflow invokes three specialist skills in order. Rows: `US-ESG-SCREENING-PIPELINE-R001`, `US-ESG-SCREENING-PIPELINE-R001.1` to `.3`.
- **FR-002**: The workflow enforces scope boundaries (no proprietary ESG score). Rows: `US-ESG-SCREENING-PIPELINE-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-ESG-SCREENING-PIPELINE-R003`, `US-ESG-SCREENING-PIPELINE-R003.1` to `.3`.
- **FR-004**: The workflow declares specialist_ids and execution_mode. Rows: `US-ESG-SCREENING-PIPELINE-R004`.

## Success Criteria

- **SC-001**: The workflow calls web-search, quant-data-ingest, data-quality-auditor in order. Rows: `US-ESG-SCREENING-PIPELINE-R001.1` through `.3`.
- **SC-002**: The workflow does not compute a proprietary ESG score. Rows: `US-ESG-SCREENING-PIPELINE-R002`.
- **SC-003**: All three failure recovery cases are present. Rows: `US-ESG-SCREENING-PIPELINE-R003.1` through `.3`.

## Assumptions

- The quant-workflow-orchestrator agent is available to run this workflow.
- All three specialist skills are installed: web-search, quant-data-ingest, data-quality-auditor.
- Publicly disclosed ESG reports and filings are accessible through web search.
- The arbora graph_orchestrate interface is available for parallel execution.

## Why a new spec

No spec owns the esg-screening-pipeline workflow that assembles publicly disclosed ESG data for downstream screening.

## Scope and interfaces

In scope: the esg-screening-pipeline workflow skill and its three composed specialist skills.

Out of scope: the individual specialist skills, the quant-data-ingest normalization engine, the data-quality-auditor rule engine, and any proprietary ESG scoring system.
