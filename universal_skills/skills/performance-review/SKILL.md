---
name: performance-review
description: 'Run an employee performance review: gather OKRs and metrics, analyze performance
  against targets, and generate a review report. Use for periodic or annual performance
  evaluations and OKR tracking.'
metadata:
  version: '1.9.0'
  spec_digest: '3c4efae84605a448bdc323f318880aaa7e604d7af100659baf343c74ea283962'
  version: '1.9.0'
  skill_type: workflow
  domain: ops-workflows
  agent: hr_operations_coordinator
  team_config:
    name: performance_review_team
    task_pattern: performance evaluation and OKR tracking
    execution_mode: sequential
    specialist_ids:
      - hr-coordinator
      - analytics-agent
      - report-generator
    tool_assignments:
      hr-coordinator: [graph_query]
      analytics-agent: [graph_query, data_science_mcp]
      report-generator: [graph_write, document_tools]
  concept: KG-2.12
---

# Performance Review Workflow

**CONCEPT:KG-2.12 — Company Operations Domain**

Periodic performance evaluation leveraging KG OKR cascading
for transparent, data-driven reviews.

<!-- spec:begin -->
## Goal

Run an employee performance review: gather OKRs and metrics, analyze performance against targets, and generate a review report.

## Steps

1. Gather OKRs via `graph_query` with cascadesTo traversal.
   - Run: `graph_query`
   - Verify: Individual OKRs have `okrProgress`.
2. Compute metrics with `graph_query` and `data_science_mcp`.
   - Run: `graph_query`
   - Verify: Completion rate and benchmarks exist.
3. Generate the review with `graph_write` and `document_tools`.
   - Run: `graph_write`
   - Verify: The document includes the OKR scorecard.
4. Persist a `PerformanceReview` node.
   - Run: `PerformanceReview`
   - Verify: `graph_query` shows the `reviewedIn` edge.

## Outputs

- `graph_query` shows the `reviewedIn` edge.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Individual OKRs have `okrProgress` | Stop, read the output of `graph_query`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: Completion rate and benchmarks exist | Stop, read the output of `graph_query`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: The document includes the OKR scorecard | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `graph_query` shows the `reviewedIn` edge | Stop, read the output of `PerformanceReview`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 0: Gather OKR Progress
**Agent**: `hr-coordinator`
**Tools**: `graph_query`

Query KG for employee's OKR hierarchy using cascadesTo traversal:
- Organization-level OKRs → Department OKRs → Individual OKRs
- okrProgress (0.0–1.0) for each objective
- Key result completion rates
- Cross-functional contributions (edges to other team's goals)

### Step 1: Compute Metrics & Trends
**Agent**: `analytics-agent`
**Tools**: `graph_query`, `data_science_mcp`

Analyze performance data:
- OKR completion rate vs. targets
- Competency growth (proficiencyLevel changes)
- Peer review scores (if available)
- Sprint velocity / throughput metrics
- Comparison to role-level benchmarks

### Step 2: Generate Review Document
**Agent**: `report-generator`
**Tools**: `graph_write`, `document_tools`

Generate structured performance review:
- Strengths and achievements
- Areas for improvement
- OKR scorecard with evidence links
- Development plan recommendations
- Compensation review recommendation (if applicable)

### Step 3: KG Persistence
**Agent**: `arbora`

Create PerformanceReview node linked to:
- Employee via reviewedIn edge
- OKR nodes via measuresGoal edges
- Next review cycle via scheduledFor

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| No OKRs | Employee unlinked | Create the missing employee-to-OKR links in the KG with `graph_write`, then re-run `graph_query` |
| Missing peer scores | None submitted | Record peer review scores as unavailable in the document and proceed |
| Rating unapproved | Manager missing | Hold the review in draft and route it to the manager for sign-off before writing `PerformanceReview` with `graph_write` |

## Output
- Performance review document (PDF/MD)
- PerformanceReview node in KG with reviewRating
- Development plan recommendations
- Compensation adjustment recommendation (for human review)

## Human Oversight Required
✅ Final performance ratings and compensation changes require manager approval.

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — Gather OKR Progress; Step 1 — Compute Metrics & Trends; Step 2 — Generate Review Document; Step 3 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
