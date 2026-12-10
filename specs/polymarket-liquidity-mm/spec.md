# US-POLYMARKET-LIQUIDITY-MM — Dual-sided market making with inventory skew balancing

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/polymarket-liquidity-mm/`
Part: skills.library — Skill library
Depends-on: mcp_market_data, mcp_portfolio, mcp_risk, mcp_orders (atomic skills/tools).
Code: `tests/test_polymarket_liquidity_mm.py`

## User Scenarios & Testing

### User Story 1 - Dual-sided market making with inventory skew (Priority: P1)

An operator needs to perform dual-sided market making with automated inventory skew balancing and capital recycling via position merging on Polymarket.

**Acceptance Scenarios**.

1. **Given** a target market, **When** the workflow runs, **Then** it reads orderbook depth and spreads (mcp_market_data, best bid below best ask), measures inventory balance (mcp_portfolio, inventory_weight + cash = account total), computes skew offsets (mcp_risk, lower ask when long, raise bid when short), places dual-sided limit orders (mcp_orders, returns one bid + one ask order id), and refreshes quotes (mcp_orders, cancels stale orders, lists only live quotes).

### User Story 2 - Enforce crossed-quote rejection (Priority: P1)

The workflow must prevent crossed quotes (bid above ask).

**Acceptance Scenarios**.

1. **Given** the skew offsets, **When** the test reads the Steps, **Then** it finds the explicit requirement that offsets lower the ask when long and raise the bid when short.

## Edge Cases

- Crossed quotes rejected: clamp offsets to the spread, replace orders.
- Inventory drifts one-sided: widen skew, merge opposing positions.
- Stale orders remain: list open orders, cancel by id, repeat Step 5.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-POLYMARKET-LIQUIDITY-MM-R001`, `US-POLYMARKET-LIQUIDITY-MM-R001.1` to `.5`.
- **FR-002**: The workflow enforces crossed-quote prevention. Rows: `US-POLYMARKET-LIQUIDITY-MM-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-POLYMARKET-LIQUIDITY-MM-R003`.

## Success Criteria

- **SC-001**: The workflow monitors, measures, skews, places, and refreshes. Rows: `US-POLYMARKET-LIQUIDITY-MM-R001.1` through `.5`.
- **SC-002**: No crossed quotes are placed. Rows: `US-POLYMARKET-LIQUIDITY-MM-R002`.

## Assumptions

- mcp_market_data, mcp_portfolio, mcp_risk, mcp_orders are available.
- Polymarket CLOB is accessible.

## Why a new spec

No spec owns the polymarket-liquidity-mm workflow that performs dual-sided market making with inventory skew.

## Scope and interfaces

In scope: the polymarket-liquidity-mm workflow skill and its five steps.

Out of scope: the individual Polymarket markets, the MCP tools, and the position merger.
