# US-PORTFOLIO-REBALANCE — Cron-based portfolio rebalancing (MVO/Risk Parity/Black-Litterman)

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/portfolio-rebalance/`
Part: skills.library — Skill library
Depends-on: emerald_exchange, data-science-mcp, meristem (profit_attribution), emerald_risk, emerald_orders (tools).
Code: `tests/test_portfolio_rebalance.py`

## User Scenarios & Testing

### User Story 1 - Cron-based portfolio rebalancing (Priority: P1)

A chief trading officer needs periodic portfolio rebalancing on Monday 9AM ET: optimize (MVO/Risk Parity/Black-Litterman), compare with Brinson attribution, generate trade list, validate risk, and execute in paper mode.

**Acceptance Scenarios**.

1. **Given** a portfolio to rebalance, **When** the cron runs, **Then** it fetches current positions (emerald_exchange_get_positions + get_account), runs optimization (data-science-mcp for MVO/Risk Parity/Black-Litterman), computes Brinson attribution (meristem profit_attribution.py), generates rebalancing trade list from target vs current weights, runs pre-trade risk validation (emerald_risk_drawdown_check), and submits orders in paper mode (emerald_orders_submit).

### User Story 2 - Enforce max-concurrent cron guard (Priority: P1)

The workflow must enforce max_concurrent: 1 to prevent overlapping runs.

**Acceptance Scenarios**.

1. **Given** the cron config, **When** the test reads it, **Then** it finds the explicit `max_concurrent: 1` guard.

## Edge Cases

- Optimization fails: retry with different parameters.
- Risk check fails: reduce trade sizes.
- Order submission fails: retry with different parameters.

## Requirements

- **FR-001**: The workflow invokes six steps. Rows: `US-PORTFOLIO-REBALANCE-R001`, `US-PORTFOLIO-REBALANCE-R001.1` to `.6`.
- **FR-002**: The workflow enforces max-concurrent: 1 cron guard. Rows: `US-PORTFOLIO-REBALANCE-R002`.
- **FR-003**: The workflow executes in paper mode by default. Rows: `US-PORTFOLIO-REBALANCE-R003`.

## Success Criteria

- **SC-001**: The workflow optimizes, attributes, generates, validates, and executes. Rows: `US-PORTFOLIO-REBALANCE-R001.1` through `.6`.
- **SC-002**: No cron overlaps occur. Rows: `US-PORTFOLIO-REBALANCE-R002`.

## Assumptions

- emerald_exchange, data-science-mcp, meristem, emerald_risk, emerald_orders are available.
- Cron scheduling is available (Monday 9AM ET).

## Why a new spec

No spec owns the portfolio-rebalance workflow that runs cron-based portfolio rebalancing.

## Scope and interfaces

In scope: the portfolio-rebalance workflow skill, its six steps, and the MVO/Risk Parity/Black-Litterman optimization.

Out of scope: the individual portfolio holdings, the optimization engine, and the order execution system.
