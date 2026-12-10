# US-ML-CLASSIFICATION-PROJECT — Build XGBoost/ML classification portfolio project

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/ml-classification-project/`
Part: skills.library — Skill library
Depends-on: data-science-mcp, xgboost/LightGBM, gh CLI, graph_write.
Code: `tests/test_ml_classification_project.py`

## User Scenarios & Testing

### User Story 1 - Build ML classification project end-to-end (Priority: P1)

A quant researcher needs to engineer technical-indicator features from S&P 500 history, train an XGBoost model to predict next-day direction, benchmark against a coin flip, evaluate risk metrics, publish the repo, and persist to the KG.

**Acceptance Scenarios**.

1. **Given** S&P 500 data, **When** the quant-researcher loads ml-classification-project, **Then** it engineers features from yfinance history (data-science-mcp, no lookahead), trains XGBoost/LightGBM classifier (time-ordered split), benchmarks accuracy/AUC against coin flip and majority baseline, evaluates Sharpe/max drawdown/CAGR vs benchmark, publishes the repo (gh repo create), and persists the project (graph_write).

### User Story 2 - Enforce no lookahead (Priority: P1)

The workflow must ensure features use only past data — no lookahead.

**Acceptance Scenarios**.

1. **Given** the feature matrix, **When** the test reads the Steps, **Then** it finds the explicit "Ensure features use only past data — no lookahead" requirement and the shifted target column verification.

## Edge Cases

- Feature engineering fails: check data availability and retry.
- Model training fails: check hyperparameters and retry.
- gh repo creation fails: retry with different repo name.

## Requirements

- **FR-001**: The workflow invokes six steps. Rows: `US-ML-CLASSIFICATION-PROJECT-R001`, `US-ML-CLASSIFICATION-PROJECT-R001.1` to `.6`.
- **FR-002**: The workflow enforces no lookahead in features. Rows: `US-ML-CLASSIFICATION-PROJECT-R002`.
- **FR-003**: The workflow publishes the repo and persists to KG. Rows: `US-ML-CLASSIFICATION-PROJECT-R003`.

## Success Criteria

- **SC-001**: The workflow trains, benchmarks, and publishes. Rows: `US-ML-CLASSIFICATION-PROJECT-R001.1` through `.6`.
- **SC-002**: No future data is used in features. Rows: `US-ML-CLASSIFICATION-PROJECT-R002`.

## Assumptions

- data-science-mcp, xgboost/LightGBM, gh CLI, and graph_write are available.
- yfinance data access is available.

## Why a new spec

No spec owns the ml-classification-project workflow that builds an ML classification portfolio project.

## Scope and interfaces

In scope: the ml-classification-project workflow skill and its six steps.

Out of scope: the XGBoost/LightGBM libraries, yfinance, and the graph database.
