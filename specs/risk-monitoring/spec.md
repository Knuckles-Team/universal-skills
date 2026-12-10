# US-RISK-MONITORING — Continuous risk surveillance on cron schedule

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/risk-monitoring/`
Part: skills.library — Skill library
Depends-on: emerald_exchange, emerald_risk, emerald_signals, emerald_orders (tools).
Code: `tests/test_risk_monitoring.py`

## User Scenarios & Testing

### User Story 1 - Cron-based continuous risk surveillance (Priority: P1)

A risk compliance officer needs continuous risk surveillance every 5 minutes: check drawdown, daily loss, regime shifts, and halt trading when thresholds are breached.

**Acceptance Scenarios**.

1. **Given** an active portfolio, **When** the cron runs, **Then** it pulls open positions (emerald_exchange_get_positions, returns position list or empty valid list), evaluates risk limits (emerald_risk_drawdown_check + emerald_risk_daily_loss_check, returns numeric risk score), checks for regime shifts (emerald_signals_regime, returns KS-test result + timestamp), halts trading when any score >= 1.0 (emerald_orders_halt, followed by position/status read showing halted), and persists the snapshot (graph_write RiskSnapshot node, graph_query returns the new node).

### User Story 2 - Enforce max-concurrent cron guard (Priority: 1)

The workflow must enforce max_concurrent: 1 to prevent overlapping cycles.

**Acceptance Scenarios**.

1. **Given** the cron config, **When** the test reads it, **Then** it finds the explicit `max_concurrent: 1` guard.

## Edge Cases

- Exchange backend unreachable: treat cycle as unverified, alert risk_compliance_officer.
- Risk score >= 1.0: call emerald_orders_halt immediately, persist snapshot with breach flagged.
- graph_write fails: keep metrics in run output, write once KG is reachable.
- Cron overlap: max_concurrent: 1 prevents, investigate slow tool call.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-RISK-MONITORING-R001`, `US-RISK-MONITORING-R001.1` to `.5`.
- **FR-002**: The workflow enforces max-concurrent: 1 cron guard. Rows: `US-RISK-MONITORING-R002`.
- **FR-003**: The workflow has four failure recovery cases. Rows: `US-RISK-MONITORING-R003`.

## Success Criteria

- **SC-001**: The workflow checks positions, evaluates limits, checks regime, halts if needed, and persists. Rows: `US-RISK-MONITORING-R001.1` through `.5`.
- **SC-002**: No cron overlaps occur. Rows: `US-RISK-MONITORING-R002`.

## Assumptions

- emerald_exchange, emerald_risk, emerald_signals, emerald_orders are available.
- Cron scheduling is available (every 5 minutes).

## Why a new spec

No spec owns the risk-monitoring workflow that runs continuous risk surveillance on cron.

## Scope and interfaces

In scope: the risk-monitoring workflow skill, its five steps, and four failure recovery cases.

Out of scope: the individual exchange, the risk evaluation engine, and the graph database.
