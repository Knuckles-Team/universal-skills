---
name: trading-debate
description: Run the TradingAgents swarm debate to vet financial hypotheses via Knowledge Graph orchestration.
metadata:
  version: '1.9.0'
  spec_digest: '3db37ac8b1fb5f9fbf0bec1bb176a78b8970680d8eb4100459227d7838a746d1'
  version: '1.9.0'
  domain: finance
  skill_type: skill
---

# Trading Debate Skill

Use this skill to orchestrate multi-agent debate to peer-review and risk-veto trading hypotheses using `arbora`.

<!-- spec:begin -->
## Goal

Run the TradingAgents swarm debate to vet financial hypotheses via Knowledge Graph orchestration.

## Steps

1. Accept a `ResearchHypothesis` or `AlphaFactor` and write its identifier down.
   - Run: `ResearchHypothesis`
   - Verify: With `graph_query` or `graph_search` that the node exists in the KG before debating it.
2. Start the debate with `graph_orchestrate(action="start_debate", task=<hypothesis>)`.
   - Run: `graph_orchestrate(action="start_debate", task=<hypothesis>)`
   - Verify: The response lists agent personas such as Risk Manager and Macro Analyst with their positions.
3. Read each persona's response from the `start_debate` result and note any breached risk threshold.
   - Run: `start_debate`
   - Verify: Every persona returned a position, and rerun the debate if one is missing.
4. Submit a veto when a risk threshold is breached with `graph_orchestrate(action="submit_risk_veto", task=<hypothesis>)`.
   - Run: `graph_orchestrate(action="submit_risk_veto", task=<hypothesis>)`
   - Verify: The response records the veto against the hypothesis.
5. Re-evaluate consensus, and on agreement link the hypothesis to a `TradingStrategy` node in the KG.
   - Run: `TradingStrategy`
   - Verify: With `graph_query` that the hypothesis now has a link to a `TradingStrategy` node.

## Outputs

- With `graph_query` that the hypothesis now has a link to a `TradingStrategy` node.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: With `graph_query` or `graph_search` that the node exists in the KG before debating it | Ingest or recreate it in the KG and use the new identifier |
| Step 2 fails | The check did not hold: The response lists agent personas such as Risk Manager and Macro Analyst with their positions | Check arbora reachability with `graph_search`, then restart the debate once it responds |
| Step 3 fails | The check did not hold: Every persona returned a position, and rerun the debate if one is missing | Check arbora reachability with `graph_search`, then restart the debate once it responds |
| Step 4 fails | The check did not hold: The response records the veto against the hypothesis | Revise the hypothesis to address the stated risk, and start a new debate on the revised text |
| Step 5 fails | The check did not hold: With `graph_query` that the hypothesis now has a link to a `TradingStrategy` node | Ingest or recreate it in the KG and use the new identifier |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `start_debate` returns no personas | arbora is unreachable or the team is not configured | Check arbora reachability with `graph_search`, then restart the debate once it responds |
| Hypothesis node not found | The `ResearchHypothesis` was never ingested | Ingest or recreate it in the KG and use the new identifier |
| Consensus never reached after a veto | Risk Manager objection is unresolved | Revise the hypothesis to address the stated risk, and start a new debate on the revised text |
