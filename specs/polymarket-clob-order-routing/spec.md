# US-POLYMARKET-CLOB-ORDER-ROUTING — Polymarket CLOB v2 order creation and routing

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/polymarket-clob-order-routing/`
Part: skills.library — Skill library
Depends-on: emerald-exchange, mcp_market_data, mcp_orders, mcp_portfolio (atomic skills/tools).
Code: `tests/test_polymarket_clob_order_routing.py`

## User Scenarios & Testing

### User Story 1 - Create, sign, and route CLOB v2 orders (Priority: P1)

An operator needs to create CLOB v2 orders on Polymarket: initialize the CLOB client with EIP-712 wallet signatures, fetch market data, construct and sign order parameters, submit to the CLOB REST endpoint, and verify fill status.

**Acceptance Scenarios**.

1. **Given** a Polymarket target, **When** the workflow runs, **Then** it initializes the CLOB client (emerald-exchange, EIP-712 signature, returns API key/secret), fetches order book depth and spreads (mcp_market_data, non-empty bids/asks), builds and signs the order (mcp_orders, signed_order_payload with signature/price/size), submits to CLOB REST (submit-clob-order, emerald-exchange, returns order id), and queries the ledger (mcp_portfolio, returns fill status + updated balance).

### User Story 2 - Enforce cryptographic signing (Priority: P1)

The workflow must cryptographically sign all orders with EIP-712 before submission.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads the Steps, **Then** it finds explicit EIP-712 wallet signature in Step 1 and signed_order_payload in Step 3.

## Edge Cases

- Credential derivation fails: reload signer key, confirm chain id, rerun.
- Submit returns invalid signature: regenerate payload, submit again.
- Order rests unfilled: cancel and rebuild at a price from fresh market_quote.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-POLYMARKET-CLOB-ORDER-ROUTING-R001`, `US-POLYMARKET-CLOB-ORDER-ROUTING-R001.1` to `.5`.
- **FR-002**: The workflow enforces EIP-712 cryptographic signing. Rows: `US-POLYMARKET-CLOB-ORDER-ROUTING-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-POLYMARKET-CLOB-ORDER-ROUTING-R003`.

## Success Criteria

- **SC-001**: The workflow initializes, fetches, builds, signs, submits, and verifies. Rows: `US-POLYMARKET-CLOB-ORDER-ROUTING-R001.1` through `.5`.
- **SC-002**: All orders are EIP-712 signed before submission. Rows: `US-POLYMARKET-CLOB-ORDER-ROUTING-R002`.

## Assumptions

- emerald-exchange, mcp_market_data, mcp_orders, mcp_portfolio are available.
- Polymarket CLOB REST API is accessible.

## Why a new spec

No spec owns the polymarket-clob-order-routing workflow that creates and routes CLOB v2 orders.

## Scope and interfaces

In scope: the polymarket-clob-order-routing workflow skill and its five steps.

Out of scope: the individual Polymarket markets, the EIP-712 wallet, and the CLOB REST API.
