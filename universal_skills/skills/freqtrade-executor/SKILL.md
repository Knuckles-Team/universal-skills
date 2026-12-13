---
name: freqtrade-executor
description: Execute paper-trading algorithms via freqtrader.
metadata:
  version: '1.9.0'
  spec_digest: '38cb737ccc509d2e57c3657bba1f5a4314c5fb4275c6a06972a0d684ee09ebc0'
  version: '1.9.0'
  domain: finance
  skill_type: skill
---

# Freqtrade Executor Skill

Use this skill to convert a vetted trading hypothesis into an executable crypto trading bot via `freqtrade`.

## Workflow
1. Read the `ConsensusRound` from the Knowledge Graph.
2. Formulate `freqtrade` strategy code from the consensus.
3. Validate against the Safety framework (Must be Paper-Trading Only).
4. Use `graph_orchestrate` (`execute_freqtrade`) to deploy the signal generation locally.

<!-- spec:begin -->
## Goal

Execute paper-trading algorithms via freqtrader.

## Steps

1. Read the `ConsensusRound` from the Knowledge Graph with `graph_query` for the round id.
   - Run: `ConsensusRound`
   - Verify: The result returns the consensus fields (signal, pair, timeframe) and is not empty.
2. Draft the `freqtrade` strategy from the consensus and save it as `user_data/strategies/<Name>.py`.
   - Run: `freqtrade`
   - Verify: `freqtrade list-strategies --userdir user_data` lists `<Name>` without errors.
3. Validate the Safety framework constraint by checking `grep -n '"dry_run"' user_data/config.json`.
   - Run: `grep -n '"dry_run"' user_data/config.json`
   - Verify: The value is `true` and refuse to continue otherwise.
4. Deploy with `graph_orchestrate` using `execute_freqtrade`.
   - Run: `graph_orchestrate`
   - Verify: The run status reports success and that the bot log shows dry-run mode.

## Outputs

- The run status reports success and that the bot log shows dry-run mode.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The result returns the consensus fields (signal, pair, timeframe) and is not empty | Run `graph_search` for recent `ConsensusRound` nodes, pick the correct id and rerun step 1. |
| Step 2 fails | The check did not hold: `freqtrade list-strategies --userdir user_data` lists `<Name>` without errors | Open the traceback, fix the named line in the strategy file and rerun `freqtrade list-strategies`. |
| Step 3 fails | The check did not hold: The value is `true` and refuse to continue otherwise | Stop, read the output of `grep -n '"dry_run"' user_data/config.json`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: The run status reports success and that the bot log shows dry-run mode | Read the `graph_orchestrate` run trace for the failing call, restore the runtime, and redeploy. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| `ConsensusRound` query returns nothing | Wrong round id or round not yet ingested | Run `graph_search` for recent `ConsensusRound` nodes, pick the correct id and rerun step 1. |
| `list-strategies` reports an import error | Generated strategy has a syntax error or missing indicator import | Open the traceback, fix the named line in the strategy file and rerun `freqtrade list-strategies`. |
| `dry_run` is `false` | Config is set for live trading | Set `"dry_run": true` in the config, and do not deploy until step 3 passes. |
| `execute_freqtrade` fails | Local freqtrade runtime unreachable | Read the `graph_orchestrate` run trace for the failing call, restore the runtime, and redeploy. |
