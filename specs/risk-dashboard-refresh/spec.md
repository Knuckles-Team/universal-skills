# US-RISK-DASHBOARD-REFRESH — Compute VaR and drawdown stats, update dashboard

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/risk-dashboard-refresh/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_risk_dashboard_refresh.py`

## User Scenarios & Testing

### User Story 1 - Fetch returns, compute VaR, and refresh risk dashboard (Priority: P1)

A quant analyst needs to pull daily asset returns, compute Value-at-Risk parameters (parametric and Monte Carlo), extract maximum drawdown ratios, and update the risk dashboard.

**Acceptance Scenarios**.

1. **Given** active portfolio holdings, **When** the quant-analyst loads risk-dashboard-refresh, **Then** it fetches daily rolling returns (data-fetcher, graph_query/sx_search, every active holding up to latest trading day), computes parametric and Monte Carlo VaR (compute-engine, graph_analyze, both methods with confidence level), measures rolling drawdown/Sharpe/Sortino (risk-assessor, covers same window as VaR), compiles the fused-risk-tearsheet (report-generator, graph_write/document_tools, shows timestamp and both metric sets), and persists with graph_write.

### User Story 2 - Enforce dual-method VaR (Priority: P1)

The workflow must compute both parametric and Monte Carlo VaR.

**Acceptance Scenarios**.

1. **Given** the VaR metrics, **When** the test reads the Steps, **Then** it finds the explicit requirement for "both parametric and Monte Carlo VaR methods."

## Edge Cases

- Returns data unavailable for a holding: skip and note.
- VaR computation fails: retry with different parameters.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-RISK-DASHBOARD-REFRESH-R001`, `US-RISK-DASHBOARD-REFRESH-R001.1` to `.5`.
- **FR-002**: The workflow enforces dual-method VaR computation. Rows: `US-RISK-DASHBOARD-REFRESH-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-RISK-DASHBOARD-REFRESH-R003`.

## Success Criteria

- **SC-001**: The workflow fetches, computes VaR, measures drawdown, compiles, and persists. Rows: `US-RISK-DASHBOARD-REFRESH-R001.1` through `.5`.
- **SC-002**: Both parametric and Monte Carlo VaR are computed. Rows: `US-RISK-DASHBOARD-REFRESH-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the risk-dashboard-refresh workflow that computes VaR and updates the risk dashboard.

## Scope and interfaces

In scope: the risk-dashboard-refresh workflow skill and its five steps across four specialist agents.

Out of scope: the individual asset returns, the VaR computation engine, and the graph database.
