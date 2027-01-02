# US-ALPHA-DISCOVERY — Automated alpha mining workflow

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `MERISTEM-ORCH-R001`.

## Delivery mapping

Component: `universal_skills/skills/alpha-discovery/`
Depends-on: emerald_exchange_get_historical, emerald_signals_alpha, emerald_signals_regime, emerald_signals_fuse, graph_write (tools).
Code: `tests/test_alpha_discovery.py`

## User Scenarios & Testing

### User Story 1 - Run automated alpha factor discovery (Priority: P1)

A quant analyst wants to scan a universe of symbols, generate alpha factors, score them with IC/IR, classify the market regime, fuse signals, and persist results to the KG.

**Acceptance Scenarios**:

1. **Given** a list of symbols and a 1-year period, **When** the quant-research-analyst loads alpha-discovery, **Then** it calls emerald_exchange_get_historical, emerald_signals_alpha, emerald_signals_regime, emerald_signals_fuse, and graph_write in DAG order, and persists AlphaFactor and TradingSignal nodes.

2. **Given** the workflow output, **When** the test reads the execution section, **Then** it finds the DAG ordering and the arbora offload fallback.

### User Story 2 - Enforce data quality at each step (Priority: P1)

Every step verifies its output before proceeding to the next.

The analyst needs each step verified, so a bad result does not reach the next step.

**Acceptance Scenarios**:

1. **Given** historical data, **When** the workflow runs Step 1, **Then** it verifies every symbol requested returned rows.
2. **Given** alpha factors, **When** the workflow runs Step 2, **Then** it verifies each factor carries IC and IR values.
3. **Given** regime classification, **When** the workflow runs Step 3, **Then** it verifies the result is one of Bull, Bear, Sideways, or Crisis.
4. **Given** fused signals, **When** the workflow runs Step 4, **Then** it verifies one fused signal per ticker.
5. **Given** persisted results, **When** the workflow runs Step 5, **Then** it verifies graph_query returns the new AlphaFactor and TradingSignal nodes.

### User Story 3 - Recover from common failures (Priority: P2)

The workflow declares three failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:

1. **Given** historical data returns empty, **When** the workflow detects this, **Then** it checks the symbol spelling and re-calls emerald_exchange_get_historical with a shorter period.
2. **Given** fusion has too few inputs, **When** the workflow detects this, **Then** it re-runs steps 2 and 3 for the affected ticker before calling emerald_signals_fuse.
3. **Given** graph_write is rejected, **When** the workflow detects this, **Then** it confirms the arbora MCP server responds and uses the exact AlphaFactor / TradingSignal node types.

### User Story 4 - Run as a DAG with arbora offload (Priority: P2)

The workflow runs as a dependency-ordered DAG. Steps with no unmet depends_on run in parallel; dependents run after prerequisites.

The person who runs it needs a declared step order with or without arbora, so results do not depend on where it runs.

**Acceptance Scenarios**:

1. **Given** arbora reachable, **When** the workflow runs, **Then** it offloads to `graph_orchestrate action=execute_workflow`.
2. **Given** arbora not reachable, **When** the workflow runs natively, **Then** Step 1 runs first, Step 2 after Step 1, Step 3 after Step 2, Step 4 after Step 3, Step 5 after Step 4 — in strict sequential order.

## Edge Cases

- Historical data returns empty for some symbols: the recovery checks spelling and shortens the period.
- Fusion has too few inputs: the recovery re-runs steps 2 and 3 for the affected ticker.
- graph_write is rejected by arbora: the recovery confirms the MCP server responds and uses correct node types.
- A specialist tool that is not available: the workflow fails and reports the missing capability.

## Requirements

- **FR-001**: The workflow invokes five tool calls in DAG order. Rows: `US-ALPHA-DISCOVERY-R001`, `US-ALPHA-DISCOVERY-R001.1` to `.5`.
- **FR-002**: The workflow verifies output at each step. Rows: `US-ALPHA-DISCOVERY-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-ALPHA-DISCOVERY-R003`, `US-ALPHA-DISCOVERY-R003.1` to `.3`.
- **FR-004**: The workflow declares DAG execution with arbora offload. Rows: `US-ALPHA-DISCOVERY-R004`.

## Success Criteria

- **SC-001**: The workflow calls all five tools in the correct DAG order. Rows: `US-ALPHA-DISCOVERY-R001.1` through `.5`.
- **SC-002**: Every step has a verification. Rows: `US-ALPHA-DISCOVERY-R002`.
- **SC-003**: All three failure recovery cases are present. Rows: `US-ALPHA-DISCOVERY-R003.1` through `.3`.

## Assumptions

- The quant-research-analyst agent is available to run this workflow.
- The emerald tools (exchange_get_historical, signals_alpha, signals_regime, signals_fuse) are available.
- The arbora graph_orchestrate interface is available for parallel execution.
- The graph_write tool can create AlphaFactor and TradingSignal nodes.

## Why a new spec

No spec owns the alpha-discovery workflow that automates alpha mining from market data through signal fusion and KG persistence.

## Scope and interfaces

In scope: the alpha-discovery workflow skill and its five tool calls.

Out of scope: the emerald market-data connector, the graph_write implementation, the AlphaFactor and TradingSignal ontology types, and the arbora MCP server.
