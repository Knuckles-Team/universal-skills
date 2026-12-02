---
name: freqtrade-executor
domain: finance
skill_type: skill
description: Execute paper-trading algorithms via freqtrader.
metadata:
  spec_digest: '0cc307b9c3e778816ad5cce354e12fa682fb74d624a1a9818ffc689bf2559d28'
  version: '1.7.0'
---

# Freqtrade Executor Skill

Use this skill to convert a vetted trading hypothesis into an executable crypto trading bot via `freqtrade`.

## Workflow
1. Read the `ConsensusRound` from the Knowledge Graph.
2. Formulate `freqtrade` strategy code from the consensus.
3. Validate against the Safety framework (Must be Paper-Trading Only).
4. Use `graph_orchestrate` (`execute_freqtrade`) to deploy the signal generation locally.

## Steps

1. Read the `ConsensusRound` from the Knowledge Graph with `graph_query` for the round id. Verify that the result returns the consensus fields (signal, pair, timeframe) and is not empty.
2. Draft the `freqtrade` strategy from the consensus and save it as `user_data/strategies/<Name>.py`. Verify that `freqtrade list-strategies --userdir user_data` lists `<Name>` without errors.
3. Validate the Safety framework constraint by checking `grep -n '"dry_run"' user_data/config.json`. Verify that the value is `true` and refuse to continue otherwise.
4. Deploy with `graph_orchestrate` using `execute_freqtrade`. Verify that the run status reports success and that the bot log shows dry-run mode.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| `ConsensusRound` query returns nothing | Wrong round id or round not yet ingested | Run `graph_search` for recent `ConsensusRound` nodes, pick the correct id and rerun step 1. |
| `list-strategies` reports an import error | Generated strategy has a syntax error or missing indicator import | Open the traceback, fix the named line in the strategy file and rerun `freqtrade list-strategies`. |
| `dry_run` is `false` | Config is set for live trading | Set `"dry_run": true` in the config, and do not deploy until step 3 passes. |
| `execute_freqtrade` fails | Local freqtrade runtime unreachable | Read the `graph_orchestrate` run trace for the failing call, restore the runtime, and redeploy. |

<!-- spec:begin -->
## Goal

Execute paper-trading algorithms via freqtrade

## Steps

1. Initialize academic-alpha-scanner
   - Run: `academic-alpha-scanner.setup`
   - Verify: All inputs available
2. Execute academic-alpha-scanner
   - Run: `academic-alpha-scanner.execute`
   - Verify: Output produced
3. Verify academic-alpha-scanner results
   - Run: `academic-alpha-scanner.verify`
   - Verify: Success criteria met
4. Complete step 1 of agent-browser
   - Run: `agent-browser.step_1`
   - Verify: Step 1 completes successfully
5. Complete step 2 of agent-browser
   - Run: `agent-browser.step_2`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- `graph_query`
- `graph_orchestrate`
- `graph_search`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
<!-- spec:end -->
