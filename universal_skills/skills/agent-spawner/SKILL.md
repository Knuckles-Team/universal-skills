---
name: agent-spawner
description: >-
  Run one isolated delegated agent from the AgentConfig model, MCP, TLS, and
  skills catalogs. Use when a bounded task needs a temporary specialist without
  mutating the parent agent; prefer Arbora delegation for graph-governed work.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '449329fee16a28d6e36bde2c4c26ad5a909c295fd993d1572a2a03605a4f612d'
  version: '1.9.0'
  author: Knuckles-Team
  domain: agent-tools
  skill_type: skill
  tags: [agent, delegation, arbora, pydantic-ai, orchestration]
---

# Agent Spawner

Run one temporary isolated agent using deployment-neutral `AgentConfig`:

```bash
python scripts/spawn_agent.py --prompt "Inspect the configured tool catalog"
```

`CHAT_MODELS`, `MCP_CONFIG`, `MCP_URL`, the custom-skills root, TLS policy, and
runtime secret resolution come from AgentConfig/XDG configuration. Provider and
model identifiers may be selected explicitly when they already exist in the
deployment's model catalog:

```bash
python scripts/spawn_agent.py \
  --provider openai \
  --model-id configured-model \
  --prompt "Perform the bounded delegated task"
```

The compatibility flags that accepted API keys, arbitrary dotenv/config paths,
base URLs, personal agent names, or disabled TLS verification are retired.
Never put credentials in arguments. The child uses strict tool guards and MCP
isolation, emits no prompt/name/path/endpoint details, and relies on the shared
transport profile. Use Arbora delegation when policy, capability provenance,
or trace-linked skill execution is required.

<!-- spec:begin -->
## Goal

Run one isolated delegated agent from the AgentConfig model, MCP, TLS, and skills catalogs.

## Steps

1. Confirm the AgentConfig catalogs resolve by running `python scripts/spawn_agent.py --help`.
   - Run: `python scripts/spawn_agent.py --help`
   - Verify: Usage prints with `--prompt`, `--provider` and `--model-id` options.
2. Write a bounded prompt and run `python scripts/spawn_agent.py --prompt "<bounded task>"`.
   - Run: `python scripts/spawn_agent.py --prompt "<bounded task>"`
   - Verify: The child exits 0 and prints a result.
3. If a specific model is needed, run `python scripts/spawn_agent.py --provider <provider> --model-id <id> --prompt "<task>"` using an id from the deployment catalog.
   - Run: `python scripts/spawn_agent.py --provider <provider> --model-id <id> --prompt "<task>"`
   - Verify: The run does not report an unknown model.

## Outputs

- The run does not report an unknown model.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Usage prints with `--prompt`, `--provider` and `--model-id` options | Pick an id that exists in the AgentConfig catalog, or omit the flags to use the default. |
| Step 2 fails | The check did not hold: The child exits 0 and prints a result | Stop, read the output of `python scripts/spawn_agent.py --prompt "<bounded task>"`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: The run does not report an unknown model | Pick an id that exists in the AgentConfig catalog, or omit the flags to use the default. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Unknown provider or model error | `--model-id` is not in the `CHAT_MODELS` catalog | Pick an id that exists in the AgentConfig catalog, or omit the flags to use the default. |
| Unrecognized argument error | Retired flags such as API keys, base URLs or dotenv paths were passed | Remove them and configure credentials and endpoints through AgentConfig and XDG configuration. |
| No MCP tools available to the child | `MCP_CONFIG` or `MCP_URL` not set in AgentConfig | Set them in the AgentConfig configuration and re-run. |
