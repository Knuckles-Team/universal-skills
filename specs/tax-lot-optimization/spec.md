# US-TAX-LOT-OPTIMIZATION — Parse lot ledger and harvest tax losses

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/tax-lot-optimization/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_tax_lot_optimization.py`

## User Scenarios & Testing

### User Story 1 - Parse lot ledger and harvest tax losses (Priority: P1)

A quant analyst needs to parse lot ledger dates, compute unrealized holding gains, harvest short/long term losses, and synthesize lot trades.

**Acceptance Scenarios**.

1. **Given** a lot ledger, **When** the quant-analyst loads tax-lot-optimization, **Then** it parses the lot ledger (data-fetcher, graph_query/sx_search, returns tax-lot-inventories with acquisition dates and cost basis), computes unrealized gains (compute-engine, graph_analyze, separates short-term and long-term), selects harvest candidates under MinTax or FIFO (risk-assessor, names the policy used), synthesizes order proposals (report-generator, graph_write/document_tools, references only lots from inventory), and persists with graph_write.

### User Story 2 - Enforce policy selection (Priority: P1)

The workflow must name the harvest policy (MinTax or FIFO) used for candidate selection.

**Acceptance Scenarios**.

1. **Given** the harvest candidates, **When** the test reads the Steps, **Then** it finds the explicit "names the policy used" requirement.

## Edge Cases

- No dividend payouts found: report and exit.
- No unrealized losses: report zero harvest candidates.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-TAX-LOT-OPTIMIZATION-R001`, `US-TAX-LOT-OPTIMIZATION-R001.1` to `.5`.
- **FR-002**: The workflow enforces named harvest policy (MinTax or FIFO). Rows: `US-TAX-LOT-OPTIMIZATION-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-TAX-LOT-OPTIMIZATION-R003`.

## Success Criteria

- **SC-001**: The workflow parses, computes, selects, synthesizes, and persists. Rows: `US-TAX-LOT-OPTIMIZATION-R001.1` through `.5`.
- **SC-002**: Harvest policy is named. Rows: `US-TAX-LOT-OPTIMIZATION-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the tax-lot-optimization workflow that parses lot ledgers and harvests tax losses.

## Scope and interfaces

In scope: the tax-lot-optimization workflow skill and its five steps across four specialist agents.

Out of scope: the individual lot ledgers, the tax calculation engine, and the graph database.
