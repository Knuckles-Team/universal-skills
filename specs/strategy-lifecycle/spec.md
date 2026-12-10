# US-STRATEGY-LIFECYCLE — Master strategy pipeline: Hypothesis → Debate → Backtest → Paper → Live

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/strategy-lifecycle/`
Part: skills.library — Skill library
Depends-on: emerald-exchange, data-science-mcp, arbora (required infrastructure services).
Code: `tests/test_strategy_lifecycle.py`

## User Scenarios & Testing

### User Story 1 - Execute full strategy lifecycle with human approval gates (Priority: P1)

A chief trading officer needs the master trading pipeline: hypothesis generation from KG signals, multi-round bull/bear debate, pre-trade risk assessment and Kelly criterion sizing, backtesting, paper trading, and live activation with human approval at every gate.

**Acceptance Scenarios**.

1. **Given** a trading direction, **When** the chief-trading-officer loads strategy-lifecycle, **Then** it generates the hypothesis (emerald_signals_alpha), runs multi-round debate (graph_orchestrate start_debate), performs pre-trade risk assessment and Kelly criterion sizing (risk_compliance_officer agent), backtests the strategy (data-science-mcp), runs paper trading period, and activates live only after all human approval gates are passed. Every strategy must pass through ALL gates before live activation.

### User Story 2 - Enforce mandatory human approval gates (Priority: P1)

Every strategy must pass through ALL gates before live activation. No skipping any gate.

**Acceptance Scanners**.

1. **Given** the workflow text, **When** the test reads it, **Then** it finds the explicit "ALL gates before live activation" and "no skipping any gate" prohibitions.

## Edge Cases

- Debate verdict is reject: stop the workflow.
- Risk assessment fails: fix the strategy and re-attempt.
- Paper trading results poor: do not proceed to live.

## Requirements

- **FR-001**: The workflow invokes six stages through four role specialists. Rows: `US-STRATEGY-LIFECYCLE-R001`, `US-STRATEGY-LIFECYCLE-R001.1` to `.6`.
- **FR-002**: The workflow enforces mandatory human approval gates at every stage. Rows: `US-STRATEGY-LIFECYCLE-R002`.
- **FR-003**: The workflow requires emerald-exchange, data-science-mcp, and arbora. Rows: `US-STRATEGY-LIFECYCLE-R003`.

## Success Criteria

- **SC-001**: The workflow completes all six stages. Rows: `US-STRATEGY-LIFECYCLE-R001.1` through `.6`.
- **SC-002**: Every gate has human approval before proceeding. Rows: `US-STRATEGY-LIFECYCLE-R002`.

## Assumptions

- emerald-exchange, data-science-mcp, and arbora infrastructure services are available.
- chief_trading_officer, risk_compliance_officer agents are available.

## Why a new spec

No spec owns the strategy-lifecycle workflow that orchestrates the full strategy lifecycle with human approval gates.

## Scope and interfaces

In scope: the strategy-lifecycle workflow skill and its six stages across four role specialists with three required infrastructure services.

Out of scope: the individual strategies, the debate engine, and the graph database.
