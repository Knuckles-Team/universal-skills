# US-PERFORMANCE-EVALUATION — Periodic performance evaluation with OKR tracking

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/performance-review/`
Depends-on: hr-coordinator, analytics-agent, report-generator (specialist agents with tools).
Code: `tests/test_performance_review.py`

## User Scenarios & Testing

### User Story 1 - Gather OKRs, compute metrics, generate review report (Priority: P1)

An HR operations coordinator needs to run an employee performance review: gather OKRs and metrics, analyze performance against targets, and generate a review report using KG OKR cascading for transparent, data-driven reviews.

**Acceptance Scenarios**.

1. **Given** an employee, **When** the coordinator loads performance-review, **Then** it gathers OKRs (hr_coordinator, graph_query with cascadesTo traversal, individual OKRs have okrProgress), computes metrics (analytics_agent, graph_query/data_science_mcp, completion rate and benchmarks exist), generates the review (report_generator, graph_write/document_tools, document includes OKR scorecard), and persists a PerformanceReview node (graph_query shows reviewedIn edge).

## Edge Cases

- OKR data missing: ask user for missing OKRs.
- Metric computation fails: retry with different parameters.
- Review generation fails: retry with different format.

## Requirements

- **FR-001**: The workflow invokes four steps across three specialist agents. Rows: `US-PERFORMANCE-EVALUATION-R001`, `US-PERFORMANCE-EVALUATION-R001.1` to `.4`.
- **FR-002**: The workflow enforces OKR cascading traversal. Rows: `US-PERFORMANCE-EVALUATION-R002`.
- **FR-003**: The workflow persists a PerformanceReview node. Rows: `US-PERFORMANCE-EVALUATION-R003`.

## Success Criteria

- **SC-001**: The workflow gathers, computes, generates, and persists. Rows: `US-PERFORMANCE-EVALUATION-R001.1` through `.4`.
- **SC-002**: OKR cascading is used for the review. Rows: `US-PERFORMANCE-EVALUATION-R002`.

## Assumptions

- The hr_operations_coordinator agent is available.
- graph_query, data_science_mcp, graph_write, document_tools are accessible.

## Why a new spec

No spec owns the performance-review workflow that runs periodic performance evaluations.

## Scope and interfaces

In scope: the performance-review workflow skill and its four steps across three specialist agents.

Out of scope: the individual employee OKRs, the metrics computation engine, and the graph database.
