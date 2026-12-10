# US-FRETRADE-EXECUTOR — Execute paper-trading algorithms via freqtrade

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/freqtrade-executor/`
Part: skills.library — Skill library
Depends-on: graph_query, graph_orchestrate, freqtrade CLI, user_data/strategies/.
Code: `tests/test_freqtrade_executor.py`

## User Scanners & Testing

### User Story 1 - Convert vetted trading hypothesis to freqtrade paper-trading bot (Priority: P1)

A quant trader needs to convert a vetted trading hypothesis into an executable crypto trading bot via freqtrade: read the ConsensusRound from the KG, formulate strategy code, validate against the Safety framework (paper-trading only), and deploy via graph_orchestrate.

**Acceptance Scanners**.

1. **Given** a vetted trading hypothesis, ** When** the trader loads freqtrade-executor, ** Then** it reads the ConsensusRound from the KG (graph_query, result returns consensus fields: signal/pair/timeframe, not empty), drafts the freqtrade strategy (save as user_data/strategies/<Name>.py, freqtrade list-strategies --userdir user_data lists <Name>), validates Safety framework (grep -n '"dry_run"' user_data/config.json, value is true), and deploys with graph_orchestrate execute_freqtrade (run status reports success, bot log shows dry-run mode).

## User Scanners & Testing

### Safety Framework: Paper-Trading Only

The workflow MUST enforce dry_run=true in config before deploying. If dry_run is false, set it to true and do not deploy until validation passes.

### Edge Cases

- ConsensusRound query returns nothing: run graph_search for recent nodes, pick correct id.
- list-strategies import error: fix syntax/indicator import and rerun.
- dry_run is false: set to true and do not deploy until step 3 passes.
- execute_freqtrade fails: read graph_orchestrate trace, restore runtime, redeploy.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-FRETRADE-EXECUTOR-R001`, `US-FRETRADE-EXECUTOR-R001.1` to `.4`.
- **FR-002**: The workflow enforces paper-trading only (dry_run=true). Rows: `US-FRETRADE-EXECUTOR-R002`.
- **FR-003**: The workflow has four failure recovery cases. Rows: `US-FRETRADE-EXECUTOR-R003`.

## Success Criteria

- **SC-001**: The workflow reads consensus, drafts strategy, validates, and deploys. Rows: `US-FRETRADE-EXECUTOR-R001.1` through `.4`.
- **SC-002**: Paper-trading only enforced (dry_run=true). Rows: `US-FRETRADE-EXECUTOR-R002`.

## Assumptions

- freqtrade CLI is installed and accessible.
- graph_orchestrate and graph_query are accessible.

## Why a new spec

No spec owns the freqtrade-executor skill that executes paper-trading algorithms via freqtrade.

## Scope and interfaces

In scope: the freqtrade-executor skill and its four steps.

Out of scope: the individual trading hypotheses, the freqtrade CLI, and the Knowledge Graph.
