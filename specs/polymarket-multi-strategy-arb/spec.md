# US-POLYMARKET-MULTI-STRATEGY-ARB — Multi-strategy Polymarket arbitrage

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/polymarket-multi-strategy-arb/`
Part: skills.library — Skill library
Depends-on: mcp_market_data, web-search, mcp_signals, mcp_strategy, mcp_orders (atomic skills/tools).
Code: `tests/test_polymarket_multi_strategy_arb.py`

## User Scenarios & Testing

### User Story 1 - Run multi-strategy arbitrage across platforms (Priority: P1)

An operator needs to execute multiple Polymarket prediction strategies covering arbitrage, news sentiment, and traditional odds differences across platforms.

**Acceptance Scenarios**.

1. **Given** a target market, **When** the workflow runs, **Then** it fetches current contract odds (mcp_market_data, price for every outcome), gathers news/social sentiment (web-search, cites at least one source), retrieves external prediction-market and sportsbook prices (mcp_signals, matches same event), compares prices to identify +EV arbitrage (mcp_strategy, returns selected_arbitrage_target), and routes execution orders (mcp_orders, returns arbitrage_execution_result).

### User Story 2 - Enforce cross-platform price matching (Priority: P1)

The workflow must verify that external odds match the same event as the Polymarket contract.

**Acceptance Scenarios**.

1. **Given** the external odds, **When** the test reads the Steps, **Then** it finds the explicit requirement that `external_market_odds` matches the same event as the contract odds from Step 1.

## Edge Cases

- No sentiment sources found: retry with different search terms.
- External odds don't match: skip the pair and note.
- Execution fails: retry with different order parameters.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-POLYMARKET-MULTI-STRATEGY-ARB-R001`, `US-POLYMARKET-MULTI-STRATEGY-ARB-R001.1` to `.5`.
- **FR-002**: The workflow enforces cross-platform price matching. Rows: `US-POLYMARKET-MULTI-STRATEGY-ARB-R002`.
- **FR-003**: The workflow covers three strategies: arbitrage, sentiment, odds differences. Rows: `US-POLYMARKET-MULTI-STRATEGY-ARB-R003`.

## Success Criteria

- **SC-001**: The workflow fetches odds, analyzes sentiment, compares prices, and executes. Rows: `US-POLYMARKET-MULTI-STRATEGY-ARB-R001.1` through `.5`.
- **SC-002**: External odds match the target event. Rows: `US-POLYMARKET-MULTI-STRATEGY-ARB-R002`.

## Assumptions

- mcp_market_data, web-search, mcp_signals, mcp_strategy, mcp_orders are available.

## Why a new spec

No spec owns the polymarket-multi-strategy-arb workflow that runs multi-strategy arbitrage across Polymarket.

## Scope and interfaces

In scope: the polymarket-multi-strategy-arb workflow skill and its five steps.

Out of scope: the individual Polymarket markets, news sources, and the strategy engine.
