# US-CRYPTO-ARBITRAGE — Parallel crypto arbitrage with pre-trade risk gate

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `MERISTEM-ORCH-R001`, `ARBORA-HARNESS-PLUGINS-R001.2`.

## Delivery mapping

Component: `universal_skills/skills/crypto-arbitrage/`
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_crypto_arbitrage.py`

## User Scenarios & Testing

### User Story 1 - Execute crypto arbitrage across exchanges (Priority: P1)

A quant analyst needs to scan exchanges for cointegrated pairs, estimate mean-reversion parameters, check on-chain signals (whale alerts, funding rates, DEX volumes), validate pre-trade risk, and submit paired orders only after risk passes.

**Acceptance Scenarios**:.

1. **Given** a list of exchanges, **When** the quant-analyst loads crypto-arbitrage, **Then** it calls data-fetcher (pair scan), compute-engine (OU estimate), risk-assessor (on-chain check), report-generator (risk check), then data-fetcher again (execute arb), and report-generator (KG persistence) in DAG order.

2. **Given** a risk check that passes, **When** the workflow runs Step 5, **Then** it submits both legs via emerald_orders_submit and verifies each leg returns an order ID and status.

3. **Given** the workflow output, **When** the test reads the output section, **Then** it finds Crypto Arbitrage results persisted in KG, structured report, and audit trail.

### User Story 2 - Enforce the pre-trade risk gate (Priority: P1)

The workflow MUST not place orders until Step 4 (risk check) explicitly passes. This is the critical safety gate.

The analyst needs this gate, so no order is placed beyond the risk limits.

**Acceptance Scenarios**:.

1. **Given** a cointegrated pair with a failing risk check, **When** the workflow runs Step 4, **Then** it does NOT execute Step 5 — the recovery reduces position size and re-runs the risk check.
2. **Given** a passing risk check, **When** the workflow runs Step 5, **Then** both legs return order IDs.

### User Story 3 - Recover from common failures (Priority: P2)

The workflow declares four failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:.

1. **Given** a risk check fails (drawdown/exposure breach), **When** the workflow detects this, **Then** it does not submit orders, reduces position size, and re-runs the risk check.
2. **Given** only one leg fills, **When** the workflow detects this, **Then** it closes or hedges the filled leg and records the unfilled leg in the report.
3. **Given** no pairs found (too short window or no overlap), **When** the workflow detects this, **Then** it extends the lookback window in Step 1 or adds exchanges to the scan.
4. **Given** order submission is rejected (credentials/balance insufficient), **When** the workflow detects this, **Then** it checks exchange credentials and balances, then resubmits with a corrected size.

### User Story 4 - Run as a parallel DAG with arbora offload (Priority: P2)

Steps 1 and 3 run first in parallel. Step 2 follows Step 1. Step 4 waits for Steps 2 and 3. Step 5 follows Step 4, and Step 6 follows Step 5.

The person who runs it needs a declared step order with or without arbora, so results do not depend on where it runs.

**Acceptance Scenarios**:.

1. **Given** arbora reachable, **When** the workflow runs, **Then** it offloads to `graph_orchestrate action=execute_workflow`.
2. **Given** arbora not reachable, **When** the workflow runs natively, **Then** Steps 1 and 3 run in parallel, and Steps 2, 4, 5 and 6 each run after their `depends_on` steps.

## Edge Cases

- A risk check fails (drawdown or exposure breach): the recovery does NOT submit orders, reduces position size, re-runs risk check.
- Only one leg fills (liquidity or latency differences): the recovery hedges the filled leg, records the unfilled leg.
- No pairs found (short window or exchange mismatch): the recovery extends lookback or adds exchanges.
- Order submission rejected (credentials or balance): the recovery checks credentials and resubmits.

## Requirements

- **FR-001**: The workflow invokes six steps with specialist agents. Rows: `US-CRYPTO-ARBITRAGE-R001`, `US-CRYPTO-ARBITRAGE-R001.1` to `.6`.
- **FR-002**: The workflow enforces a pre-trade risk gate before Step 5. Rows: `US-CRYPTO-ARBITRAGE-R002`.
- **FR-003**: The workflow has four failure recovery cases. Rows: `US-CRYPTO-ARBITRAGE-R003`, `US-CRYPTO-ARBITRAGE-R003.1` to `.4`.
- **FR-004**: The workflow declares parallel execution_mode and four specialist agents with tool assignments. Rows: `US-CRYPTO-ARBITRAGE-R004`.

## Success Criteria

- **SC-001**: The workflow calls all six steps in the correct DAG order. Rows: `US-CRYPTO-ARBITRAGE-R001.1` through `.6`.
- **SC-002**: The risk check (Step 4) explicitly gates order submission (Step 5). Rows: `US-CRYPTO-ARBITRAGE-R002`.
- **SC-003**: All four failure recovery cases are present with concrete actions. Rows: `US-CRYPTO-ARBITRAGE-R003.1` through `.4`.

## Assumptions

- The quant-analyst agent is available to run this workflow.
- The four specialist agents are available with their specified tools.
- The arbora graph_orchestrate interface is available for parallel execution.
- Cryptocurrency exchange APIs (via cross_market_arb.py, crypto_connector.py) are accessible.
- The emerald_orders_submit and emerald_risk_drawdown_check tools are available.

## Why a new spec

No spec owns the crypto-arbitrage workflow that executes arbitrage across exchanges with a pre-trade risk gate.

## Scope and interfaces

In scope: the crypto-arbitrage workflow skill and its six steps across four specialist agents, including the pre-trade risk gate.

Out of scope: the cross_market_arb.py CointegrationAnalyzer, crypto_connector.py OnChainAnalytics, the emerald exchange APIs, the graph database, and the emerald order execution engine.
