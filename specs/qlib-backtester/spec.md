# US-QLIB-BACKTESTER — Execute rigorous backtesting on alpha factors using Qlib

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/qlib-backtester/`
Part: skills.library — Skill library
Depends-on: graph_analyze, graph_orchestrate, graph_query, graph_write, pyqlib.
Code: `tests/test_qlib_backtester.py`

## User Scanners & Testing

### User Story 1 - Backtest alpha factors and update KG with results (Priority: P1)

A quant researcher needs to execute rigorous backtesting on alpha factors using Qlib: receive the hypothesis and alpha signals, formulate Qlib dataset configuration, submit via graph_analyze or graph_orchestrate, extract Sharpe/IC/Return metrics, and write a BacktestResult to the KG linked to the Alpha factor.

**Acceptance Scanners**.

1. **Given** a hypothesis and alpha signals, ** When** the researcher loads qlib-backtester, ** Then** it receives the evaluate_alpha payload (factor expression, instrument universe, date range named), formulates the Qlib dataset configuration (python3 -c "import qlib" succeeds, config start/end dates fall inside available data), submits the request (graph_analyze evaluate_alpha or graph_orchestrate run_qlib_backtest, returns run id), extracts Sharpe/IC/Return (all three metrics numeric and not NaN), and writes a BacktestResult to the KG (graph_write action=add_node, linked to the Alpha factor, graph_query returns node and link).

## User Scanners & Testing

### Failure Recovery

- Empty metrics: narrow dates to available range and resubmit.
- import qlib fails: install pyqlib or route to data-science node.
- BacktestResult not linked: look up Alpha node id and add edge explicitly.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-QLIB-BACKTESTER-R001`, `US-QLIB-BACKTESTER-R001.1` to `.5`.
- **FR-002**: The workflow enforces Sharpe/IC/Return are all numeric and not NaN. Rows: `US-QLIB-BACKTESTER-R002`.
- **FR-003**: The workflow writes BacktestResult linked to the Alpha factor. Rows: `US-QLIB-BACKTESTER-R003`.

## Success Criteria

- **SC-001**: The workflow receives hypothesis, formulates config, submits, extracts metrics, and writes to KG. Rows: `US-QLIB-BACKTESTER-R001.1` through `.5`.
- **SC-002**: Sharpe/IC/Return are all numeric and not NaN. Rows: `US-QLIB-BACKTESTER-R002`.

## Assumptions

- Qlib/pyqlib is installed on the executing node.
- graph_analyze and graph_orchestrate are accessible.

## Why a new spec

No spec owns the qlib-backtester skill that executes rigorous backtesting on alpha factors.

## Scope and interfaces

In scope: the qlib-backtester skill and its five steps.

Out of scope: the individual alpha factors, the Qlib library, and the Knowledge Graph.
