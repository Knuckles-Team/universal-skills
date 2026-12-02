---
name: microstructure-trading-loop
skill_type: workflow
description: >-
  Orchestrates the KG-driven microstructure trading loop end-to-end: curate
  trading books/research into the knowledge graph, backtest microstructure
  signals and write priors back, seed Bayesian signal fusion from those priors,
  run paper-first trading decisions via the curated trading team, journal each
  decision, and evaluate (human-gated) stage graduation.
domain: finance-workflows
agent: quant_analyst
team_config:
  name: trading_paper_v1
  task_pattern: >-
    multi-asset paper-first trade research, validation, sizing and staged
    execution across equities, crypto, prediction markets, and derivatives
  execution_mode: parallel
  specialist_ids:
    - market-analyst
    - alpha-strategist
    - risk-manager
    - execution-specialist
    - attribution-analyst
  tool_assignments:
    market-analyst: [graph_search, document_process, emerald_exchange_get_quote, emerald_exchange_get_historical]
    alpha-strategist: [graph_query, ontology_query, emerald_signals, emerald_strategy]
    risk-manager: [graph_query, graph_analyze, emerald_risk]
    execution-specialist: [emerald_orders_submit, emerald_orders_cancel, emerald_orders_status, emerald_market_making]
    attribution-analyst: [graph_write, emerald_exchange_get_positions, emerald_exchange_get_account]
tags: [microstructure, knowledge-graph, signal-fusion, paper-first, lifecycle]
concept: CONCEPT:EE-040
metadata:
  spec_digest: 'be2d1a8596fffe78c22f66a0aa7d56d0d4224033d9d3d3a57850adcc8c9c56ed'
  version: '1.7.0'
---

# Microstructure Trading Loop

**CONCEPT:EE-040**

Orchestrates the full KG-driven microstructure trading loop built on the
`feat/trading-agent-microstructure` work across emerald-exchange, meristem,
medulla, and data-science-mcp. The loop curates trading knowledge into the
knowledge graph, turns backtested results into measured signal priors that drive
signal-fusion weights, runs **paper-first** decisions through the curated trading
team, and only ever *reports* graduation eligibility — promotion to live remains a
human action.

The two ingestion roots (`ingest-knowledge`, `research-goldenloop`) run in
parallel and converge at `register-substrate`; everything downstream is a linear
chain so each stage consumes the prior stage's KG state.

## Steps

1. Ingest knowledge and research with `organize_trading_knowledge` and the research golden-loop. Verify that `trading-knowledge-nodes` and `ingested-research-concepts` are non-empty.
2. Register the substrate with `seed_trading_team`. Verify that `teamcfg:trading_paper_v1` and the `MicrostructureSignal` candidates exist via `graph_query`.
3. Backtest each signal with `emerald_strategy_*` `backtest` and write priors with `record_backtest_outcome`. Verify that `signal-priors-written` excludes signals with `pbo > 0.5`.
4. Seed fusion with `seed_from_kg` and fuse via `emerald_signals_*` `fuse`. Verify that the convergence gate result is passing before any decision is emitted.
5. Run paper-first decisions with `emerald_orders_submit` and `emerald_market_making_*`. Verify that every order routes to the PAPER backend per `execution_policy.json`.
6. Journal each decision with `graph_write` as a `TradeJournalNode`. Verify that `graph_query` returns one node per decision.
7. Report graduation with `RiskGuard.evaluate_graduation`. Verify that the report states eligibility and the stage is unchanged.

### Step 0: ingest-knowledge
**Agent**: `market-analyst`
**Tools**: `graph_search, document_process`

Ingest trading books, papers, PDFs, and notes and ORGANISE them into the trading
knowledge taxonomy via `meristem.knowledge_graph.distillation.trading_curator`
(`organize_trading_knowledge`): each extracted concept is classified into a
Strategy/Risk/Execution concept node with citations and confidence, and order-flow
chapters seed `MicrostructureSignal` nodes (`DERIVED_FROM`). Knowledge is organised,
not dumped.
Expected: `trading-knowledge-nodes`, `seeded-signal-stubs`

### Step 1: research-goldenloop
**Agent**: `market-analyst`
**Tools**: `graph_search`

Run the research golden-loop over the q-fin cluster (`research_pipeline`
RELEVANCE_TAXONOMY `trading` + `q-fin.*` categories): discover and score
microstructure / execution / risk papers, ingest the relevant ones, and route them
through the same `trading_curator` organise pass so papers and books land in one
typed taxonomy.
Expected: `ingested-research-concepts`

### Step 2: register-substrate [depends_on: Step 0, Step 1]
**Agent**: `alpha-strategist`
**Tools**: `ontology_query, graph_query`

Ensure the trading ontology (`ontology_trading.ttl`), the `MicrostructureSignal`
candidates, and the curated `teamcfg:trading_paper_v1` TeamConfig are registered in
the KG (`meristem.graph.trading_team_seed.seed_trading_team`). This is the
substrate the rest of the loop reasons over.
Expected: `registered-signals`, `seeded-team-config`

### Step 3: backtest-signals [depends_on: Step 2]
**Agent**: `risk-manager`
**Tools**: `graph_analyze, graph_query`

Backtest each candidate microstructure signal via emerald `emerald_strategy_*`
(`backtest`) / data-science-mcp `quant_validation`, computing deflated Sharpe,
PBO, and hit-rate. Write the measured results back onto each `MicrostructureSignal`
node as priors (`FinanceEngineMixin.record_backtest_outcome`), discarding signals
with `pbo > 0.5` or `standalone_sharpe <= 0`.
Expected: `signal-priors-written`

### Step 4: seed-fusion [depends_on: Step 3]
**Agent**: `alpha-strategist`
**Tools**: `graph_query, emerald_signals_*`

Seed `BayesianSignalFusion` from the stored priors
(`seed_from_kg`: weight = directional_accuracy × standalone_sharpe) and fuse the
live signal directions through emerald `emerald_signals_*` (`fuse`). Require the
convergence gate to pass before any decision is emitted.
Expected: `fused-conviction`, `convergence-gate-result`

### Step 5: paper-decisions [depends_on: Step 4]
**Agent**: `execution-specialist`
**Tools**: `emerald_orders_submit, emerald_market_making_*`

Compose/reuse the trading team and run paper-first decisions: size via Kelly
through the risk guards, route to the PAPER backend, and apply the queue-position /
toxicity / conviction gates. The staged-execution policy (`execution_policy.json`)
keeps this on paper; live submission is refused unless a human has promoted the
stage.
Expected: `paper-orders`, `quote-decisions`

### Step 6: journal-decisions [depends_on: Step 5]
**Agent**: `attribution-analyst`
**Tools**: `graph_write`

Write one `TradeJournalNode` per decision (instrument, stage, direction, size,
signals used, priors snapshot, rationale, regime) via `graph_write`, closing the
feedback loop so recurring profitable patterns can later be distilled into reusable
strategy concepts.
Expected: `trade-journal-entries`

### Step 7: evaluate-graduation [depends_on: Step 6]
**Agent**: `risk-manager`
**Tools**: `graph_query`

Run `RiskGuard.evaluate_graduation` against the journal + priors and REPORT whether
the current stage is eligible to advance (paper → advisory → bounded-autonomous).
This is eligibility-only: the workflow NEVER changes the stage. Promotion requires a
human running `approve_stage` with the `EMERALD_STAGE_APPROVAL_TOKEN`; the agent can
never self-escalate.
Expected: `graduation-eligibility-report`

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Convergence gate fails | Priors too weak or contradictory | Stop before decisions and re-run the backtest with more data |
| Live order refused | Stage not promoted by a human | Keep paper routing and leave promotion to `approve_stage` |
| No signals survive backtest | All candidates have `pbo > 0.5` | Ingest more research via the golden-loop and repeat registration |

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — ingest-knowledge; Step 1 — research-goldenloop
- **After level 0:** Step 2 — register-substrate
- **After level 1:** Step 3 — backtest-signals
- **After level 2:** Step 4 — seed-fusion
- **After level 3:** Step 5 — paper-decisions
- **After level 4:** Step 6 — journal-decisions
- **After level 5:** Step 7 — evaluate-graduation

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Full KG-driven microstructure trading loop

## Steps

1. Initialize mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.setup`
   - Verify: All inputs available
2. Execute mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.execute`
   - Verify: Output produced
3. Verify mcp-endpoint-oidc-tls-hardening results
   - Run: `mcp-endpoint-oidc-tls-hardening.verify`
   - Verify: Success criteria met
4. Complete step 1 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 1 completes successfully
5. Complete step 2 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- `graph_query`
- `graph_orchestrate`
- `graph_analyze`
- `graph_write`
- `graph_search`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
<!-- spec:end -->
