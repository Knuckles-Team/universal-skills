# US-FREQTRADE-STRATEGY-DEPLOY — Freqtrade strategy scaffold, optimize, dry-run, live

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `MERISTEM-ORCH-R001`, `ARBORA-HARNESS-PLUGINS-R001.2`.

## Delivery mapping

Component: `universal_skills/skills/freqtrade-strategy-deploy/`
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_freqtrade_strategy_deploy.py`

## User Scenarios & Testing

### User Story 1 - Deploy a Freqtrade strategy from scaffold to live (Priority: P1)

A quant analyst needs to scaffold a standard-compliant Python strategy file, run parallel hyperparameter optimizations, dry-run the strategy, and elevate to live webhook monitoring.

**Acceptance Scenarios**:.

1. **Given** a trading pair and timeframe, **When** the quant-analyst loads freqtrade-strategy-deploy, **Then** it calls data-fetcher (code strategy), compute-engine (hyperopt), risk-assessor (dry-run), report-generator (live deploy, KG persistence) in DAG order, and returns freqtrade-strategy-file, optimized-hyperparameters, dry-run-stability-metrics, and live-deployment-logs.

### User Story 2 - Enforce pre-trade validation (Priority: P1)

The workflow must pass dry-run stability checks before elevating to live trading.

The analyst needs this check, so a failing strategy never trades live.

**Acceptance Scenarios**:.

1. **Given** a strategy that fails dry-run, **When** the workflow runs Step 3, **Then** it does NOT elevate to Step 4 until dry-run-stability-metrics shows a connected exchange and no errors.

### User Story 3 - Recover from common failures (Priority: P2)

The workflow declares three failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:.

1. **Given** strategy compilation fails, **When** the workflow detects this, **Then** it fixes the Python syntax and re-compiles.
2. **Given** hyperopt fails to converge, **When** the workflow detects this, **Then** it increases the number of epochs or relaxes the search space and re-runs.
3. **Given** dry-run fails, **When** the workflow detects this, **Then** it fixes the strategy logic and re-runs the dry-run.

### User Story 4 - Run as a parallel DAG with arbora offload (Priority: P2)

The workflow declares execution_mode: parallel and specialist_ids with tool assignments.

The person who runs it needs a declared step order with or without arbora, so results do not depend on where it runs.

**Acceptance Scenarios**:.

1. **Given** arbora reachable, **When** the workflow runs, **Then** it offloads to `graph_orchestrate action=execute_workflow`.
2. **Given** arbora not reachable, **When** the workflow runs natively, **Then** Steps run in dependency order.

## Edge Cases

- Strategy compilation fails: the recovery fixes Python syntax and re-compiles.
- Hyperopt fails to converge: the recovery increases epochs or relaxes search space.
- Dry-run fails: the recovery fixes strategy logic and re-runs.

## Requirements

- **FR-001**: The workflow invokes five steps with specialist agents. Rows: `US-FREQTRADE-STRATEGY-DEPLOY-R001`, `US-FREQTRADE-STRATEGY-DEPLOY-R001.1` to `.5`.
- **FR-002**: The workflow enforces dry-run stability before live deployment. Rows: `US-FREQTRADE-STRATEGY-DEPLOY-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-FREQTRADE-STRATEGY-DEPLOY-R003`, `US-FREQTRADE-STRATEGY-DEPLOY-R003.1` to `.3`.
- **FR-004**: The workflow declares parallel execution_mode and four specialist agents with tool assignments. Rows: `US-FREQTRADE-STRATEGY-DEPLOY-R004`.

## Success Criteria

- **SC-001**: The workflow calls all five steps in the correct DAG order. Rows: `US-FREQTRADE-STRATEGY-DEPLOY-R001.1` through `.5`.
- **SC-002**: The workflow enforces dry-run stability before live. Rows: `US-FREQTRADE-STRATEGY-DEPLOY-R002`.
- **SC-003**: All three failure recovery cases are present. Rows: `US-FREQTRADE-STRATEGY-DEPLOY-R003.1` through `.3`.

## Assumptions

- The quant-analyst agent is available to run this workflow.
- The four specialist agents are available with their specified tools.
- The arbora graph_orchestrate interface is available for parallel execution.
- Freqtrade CLI is installed and configured with an exchange.

## Why a new spec

No spec owns the freqtrade-strategy-deploy workflow that scaffolds, optimizes, dry-runs, and deploys Freqtrade strategies.

## Scope and interfaces

In scope: the freqtrade-strategy-deploy workflow skill and its five steps across four specialist agents.

Out of scope: the Freqtrade CLI, the exchange APIs, the individual agent implementations, and the graph_write implementation.
