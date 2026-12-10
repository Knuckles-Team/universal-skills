# US-VOLATILITY-FORECAST-PROJECT — Build GARCH volatility forecasting portfolio project

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/volatility-forecast-project/`
Part: skills.library — Skill library
Depends-on: data-science-mcp, arch library, gh CLI, graph_write.
Code: `tests/test_volatility_forecast_project.py`

## User Scenarios & Testing

### User Story 1 - Build GARCH volatility forecasting project (Priority: P1)

A risk analyst needs to build the volatility-forecasting portfolio project: fit GARCH models to forecast daily volatility, compare the forecast against realized volatility, evaluate the fit, and publish a GitHub repo.

**Acceptance Scenarios**.

1. **Given** price data, **When** the risk-analyst loads volatility-forecast-project, **Then** it pulls prices and computes daily returns (data-science-mcp, yfinance, no missing values), fits GARCH(1,1) with arch library (fit summary shows converged estimates), produces out-of-sample forecasts aligned to realized vol (forecast-realized-pairs with matching dates), evaluates with RMSE and QLIKE (both metrics reported with under/over-prediction analysis), publishes the repo (gh repo create, README with plots and metrics), and persists to KG (graph_write, graph_query returns new nodes).

### User Story 2 - Enforce RMSE and QLIKE evaluation (Priority: P1)

The workflow must evaluate both RMSE and QLIKE metrics.

**Acceptance Scenarios**.

1. **Given** the evaluation results, **When** the test reads the Steps, **Then** it finds the explicit requirement for both RMSE and QLIKE metrics with under/over-prediction analysis.

## Edge Cases

- Price data has missing values: check data source and retry.
- GARCH fit fails: try different order or parameters.
- gh repo creation fails: retry with different repo name.

## Requirements

- **FR-001**: The workflow invokes six steps. Rows: `US-VOLATILITY-FORECAST-PROJECT-R001`, `US-VOLATILITY-FORECAST-PROJECT-R001.1` to `.6`.
- **FR-002**: The workflow enforces RMSE and QLIKE evaluation. Rows: `US-VOLATILITY-FORECAST-PROJECT-R002`.
- **FR-003**: The workflow publishes the repo and persists to KG. Rows: `US-VOLATILITY-FORECAST-PROJECT-R003`.

## Success Criteria

- **SC-001**: The workflow fits GARCH, forecasts, evaluates, and publishes. Rows: `US-VOLATILITY-FORECAST-PROJECT-R001.1` through `.6`.
- **SC-002**: Both RMSE and QLIKE are reported. Rows: `US-VOLATILITY-FORECAST-PROJECT-R002`.

## Assumptions

- data-science-mcp, arch library, gh CLI, and graph_write are available.
- yfinance data access is available.

## Why a new spec

No spec owns the volatility-forecast-project workflow that builds GARCH volatility forecasting projects.

## Scope and interfaces

In scope: the volatility-forecast-project workflow skill and its six steps.

Out of scope: the individual price data, the GARCH fitting engine, and the graph database.
