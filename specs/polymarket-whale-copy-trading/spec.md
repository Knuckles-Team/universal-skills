# US-POLYMARKET-WHALE-COPY-TRADING — Mirror whale wallet trades to local ledger

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/polymarket-whale-copy-trading/`
Part: skills.library — Skill library
Depends-on: mcp_signals, database-tools, mcp_risk, mcp_orders (atomic skills/tools).
Code: `tests/test_polymarket_whale_copy_trading.py`

## User Scenarios & Testing

### User Story 1 - Mirror whale wallet trades in real-time (Priority: P1)

An operator needs to mirror leaderboard whale wallet trades in real-time, syncing activity to a local database ledger with risk validation and order mirroring.

**Acceptance Scenarios**.

1. **Given** tracked wallet addresses, **When** the workflow runs, **Then** it polls whale trades (mcp_signals, returns wallet/market/side/size), records detection to Supabase (database-tools, exactly one row per event id), sizes the copy trade (mcp_risk, within balance and allocation %), places the mirrored order (mcp_orders, returns order id + status), and updates the historical ledger (database-tools, updated_ledger_record).

### User Story 2 - Enforce deduplication (Priority: P1)

The workflow must avoid duplicating whale trade events.

**Acceptance Scenarios**.

1. **Given** a whale trade event, **When** the test reads the Steps, **Then** it finds the explicit "exactly one row for the event id" deduplication requirement.

## Edge Cases

- Whale trade event format invalid: retry with different polling parameters.
- Risk validation fails: reduce trade size.
- Order placement fails: retry with different order parameters.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-POLYMARKET-WHALE-COPY-TRADING-R001`, `US-POLYMARKET-WHALE-COPY-TRADING-R001.1` to `.4`.
- **FR-002**: The workflow enforces event deduplication. Rows: `US-POLYMARKET-WHALE-COPY-TRADING-R002`.
- **FR-003**: The workflow syncs to a local database ledger. Rows: `US-POLYMARKET-WHALE-COPY-TRADING-R003`.

## Success Criteria

- **SC-001**: The workflow polls, records, sizes, places, and updates. Rows: `US-POLYMARKET-WHALE-COPY-TRADING-R001.1` through `.4`.
- **SC-002**: No duplicate whale trade events are recorded. Rows: `US-POLYMARKET-WHALE-COPY-TRADING-R002`.

## Assumptions

- mcp_signals, database-tools, mcp_risk, mcp_orders are available.
- Supabase and Polymarket CLOB are accessible.

## Why a new spec

No spec owns the polymarket-whale-copy-trading workflow that mirrors whale wallet trades.

## Scope and interfaces

In scope: the polymarket-whale-copy-trading workflow skill and its four steps.

Out of scope: the individual whale wallets, the Supabase database, and the Polymarket markets.
