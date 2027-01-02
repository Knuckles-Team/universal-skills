# US-ALPHA-FACTOR-MINING — Parallel alpha factor mining and portfolio fusion

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `MERISTEM-ORCH-R001`, `ARBORA-HARNESS-PLUGINS-R001.2`.

## Delivery mapping

Component: `universal_skills/skills/alpha-factor-mining/`
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_alpha_factor_mining.py`

## User Scenarios & Testing

### User Story 1 - Mine alpha factors in parallel and fuse a target portfolio (Priority: P1)

A quant analyst needs to compute momentum, fundamental quality, and news sentiment factor signals in parallel, fuse them, remove collinearity, and optimize portfolio weights. The workflow runs as a parallel DAG with four specialist agents.

**Acceptance Scenarios**:.

1. **Given** a target universe, **When** the quant-analyst loads alpha-factor-mining, **Then** it calls data-fetcher (technical), compute-engine (fundamental), risk-assessor (sentiment) in parallel, fuses the three factor sets in Step 4, and persists optimized-portfolio-weights in Step 5.

2. **Given** the workflow output, **When** the test reads the output section, **Then** it finds Alpha Factor Mining results persisted in KG, structured report, and audit trail with timestamps and agent attributions.

### User Story 2 - Enforce data quality at each factor step (Priority: P1)

Each factor step verifies its output before the fusion step runs.

The analyst needs each step verified, so a bad result does not reach the next step.

**Acceptance Scenarios**:.

1. **Given** tick logs and filings, **When** the workflow runs Step 1 (technical), **Then** it verifies technical-factors contains momentum, RSI and mean-reversion columns with no empty series.
2. **Given** filing data, **When** the workflow runs Step 2 (fundamental), **Then** it verifies fundamental-factors includes PE, debt-to-equity and gross margin for each instrument.
3. **Given** news and transcripts, **When** the workflow runs Step 3 (sentiment), **Then** it verifies sentiment-factors has a score per instrument and date.

### User Story 3 - Recover from common failures (Priority: P2)

The workflow declares four failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:.

1. **Given** a factor series is empty, **When** the workflow detects this, **Then** it narrows the universe to instruments with data and re-runs that factor's step.
2. **Given** fusion fails on collinearity, **When** the workflow detects this, **Then** it drops the weaker factor from the fusion inputs and re-runs Step 4.
3. **Given** optimizer returns infeasible weights, **When** the workflow detects this, **Then** it relaxes the risk budget constraint and re-solves.
4. **Given** KG write is rejected, **When** the workflow detects this, **Then** it adds the missing fields named in the Step 5 text and calls graph_write again.

### User Story 4 - Run as a parallel DAG with arbora offload (Priority: P2)

The workflow declares execution_mode: parallel and specialist_ids with tool assignments. Steps 1-3 run in parallel; Step 4 depends on all three; Step 5 depends on Step 4.

The person who runs it needs a declared step order with or without arbora, so results do not depend on where it runs.

**Acceptance Scenarios**:.

1. **Given** arbora reachable, **When** the workflow runs, **Then** it offloads to `graph_orchestrate action=execute_workflow` for true parallel/swarm execution.
2. **Given** arbora not reachable, **When** the workflow runs natively, **Then** Steps 1-3 run in parallel, Step 4 runs after all three, Step 5 runs after Step 4.

## Edge Cases

- A factor series is empty (tick logs or filings missing): the recovery narrows the universe and re-runs that factor's step.
- Fusion fails on collinearity (two factors are near-duplicates): the recovery drops the weaker factor.
- Optimizer returns infeasible weights (risk budget too tight): the recovery relaxes the risk budget.
- KG write is rejected (required metadata missing): the recovery adds the missing fields.

## Requirements

- **FR-001**: The workflow invokes five steps with specialist agents in DAG order. Rows: `US-ALPHA-FACTOR-MINING-R001`, `US-ALPHA-FACTOR-MINING-R001.1` to `.5`.
- **FR-002**: The workflow declares parallel execution_mode and four specialist agents with tool assignments. Rows: `US-ALPHA-FACTOR-MINING-R002`.
- **FR-003**: The workflow has four failure recovery cases. Rows: `US-ALPHA-FACTOR-MINING-R003`, `US-ALPHA-FACTOR-MINING-R003.1` to `.4`.
- **FR-004**: The workflow fuses three parallel factor sets and optimizes portfolio weights. Rows: `US-ALPHA-FACTOR-MINING-R004`.

## Success Criteria

- **SC-001**: The workflow calls all four specialist agents in the correct DAG order. Rows: `US-ALPHA-FACTOR-MINING-R001.1` through `.5`.
- **SC-002**: Steps 1-3 run in parallel, Step 4 fuses, Step 5 persists. Rows: `US-ALPHA-FACTOR-MINING-R001.4`, `US-ALPHA-FACTOR-MINING-R001.5`.
- **SC-003**: All four failure recovery cases are present. Rows: `US-ALPHA-FACTOR-MINING-R003.1` through `.4`.

## Assumptions

- The quant-analyst agent is available to run this workflow.
- The four specialist agents are available with their specified tools.
- The arbora graph_orchestrate interface is available for parallel execution.
- High-frequency tick logs, filing data, and news/transcripts are accessible.

## Why a new spec

No spec owns the alpha-factor-mining workflow that computes momentum, fundamental, and sentiment factors in parallel and fuses a target portfolio.

## Scope and interfaces

In scope: the alpha-factor-mining workflow skill and its five steps across four specialist agents.

Out of scope: the individual agent implementations, the graph database, and any live-trade execution systems.
