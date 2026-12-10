# US-TRADING-DEBATE — Run multi-agent debate to vet financial trading hypotheses

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/trading-debate/`
Part: skills.library — Skill library
Depends-on: arbora, graph_orchestrate, graph_query, graph_search (tools).
Code: `tests/test_trading_debate.py`

## User Scanners & Testing

### User Story 1 - Orchestrate multi-agent debate to peer-review trading hypotheses (Priority: P1)

A quant researcher needs to orchestrate multi-agent debate to peer-review and risk-veto trading hypotheses using arbora: accept a ResearchHypothesis or AlphaFactor, start the debate, read persona responses, submit risk vetoes when thresholds are breached, and link agreed hypotheses to TradingStrategy nodes.

**Acceptance Scanners**.

1. **Given** a ResearchHypothesis or AlphaFactor, ** When** the researcher loads trading-debate, ** Then** it accepts the hypothesis (graph_query or graph_search, node exists in KG), starts the debate (graph_orchestrate action=start_debate, response lists agent personas: Risk Manager, Macro Analyst, with positions), reads each persona's response (every persona returned a position, rerun debate if one is missing), submits vetoes when risk threshold breached (graph_orchestrate action=submit_risk_veto, response records veto against hypothesis), and on consensus links the hypothesis to a TradingStrategy node (graph_query confirms hypothesis has link to TradingStrategy node).

## User Scanners & Testing

### Failure Recovery

- start_debate returns no personas: check arbora reachability with graph_search, restart debate.
- Hypothesis node not found: ingest/recreate in KG, use new identifier.
- Consensus never reached after veto: revise hypothesis to address risk, start new debate.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-TRADING-DEBATE-R001`, `US-TRADING-DEBATE-R001.1` to `.5`.
- **FR-002**: The workflow enforces every persona returns a position. Rows: `US-TRADING-DEBATE-R002`.
- **FR-003**: The workflow links agreed hypotheses to TradingStrategy nodes. Rows: `US-TRADING-DEBATE-R003`.

## Success Criteria

- **SC-001**: The workflow accepts hypothesis, starts debate, reads responses, submits vetoes, and links. Rows: `US-TRADING-DEBATE-R001.1` through `.5`.
- **SC-002**: Every persona returns a position. Rows: `US-TRADING-DEBATE-R002`.

## Assumptions

- The arbora MCP server is accessible.
- graph_orchestrate and graph_query are accessible.

## Why a new spec

No spec owns the trading-debate skill that runs multi-agent debate to vet trading hypotheses.

## Scope and interfaces

In scope: the trading-debate skill and its five steps.

Out of scope: the individual hypotheses, the arbora MCP server, and the Knowledge Graph.
