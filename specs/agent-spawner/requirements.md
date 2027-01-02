# US-AGENT-SPAWNER requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_agent_spawner.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-AGENT-SPAWNER-R001` | **The skill invokes spawn_agent.py with bounded prompts and AgentConfig.** Rows: `US-AGENT-SPAWNER-R001.1` to `.3`. Depends: US-AGENT-SPAWNER-R001.1, US-AGENT-SPAWNER-R001.2, US-AGENT-SPAWNER-R001.3. | Every child row. |
| `US-AGENT-SPAWNER-R001.1` | **Step 1: bootstrap.** Run `python scripts/spawn_agent.py --help`. Verify that usage prints with --prompt, --provider and --model-id options. Depends: none. | `tests/test_agent_spawner.py::test_step1_help` |
| `US-AGENT-SPAWNER-R001.2` | **Step 2: spawn with bounded prompt.** Run `python scripts/spawn_agent.py --prompt "<bounded task>"`. Verify that the child exits 0 and prints a result. Depends: none. | `tests/test_agent_spawner.py::test_step2_spawn` |
| `US-AGENT-SPAWNER-R001.3` | **Step 3: spawn with specific provider and model.** Run `python scripts/spawn_agent.py --provider <provider> --model-id <id> --prompt "<task>"` using an id from the deployment catalog. Verify that the run does not report an unknown model. Depends: none. | `tests/test_agent_spawner.py::test_step3_provider` |
| `US-AGENT-SPAWNER-R002` | **The skill enforces security boundaries.** No credentials in arguments. MCP isolation. No sensitive output. Depends: none. | `tests/test_agent_spawner.py::test_security_boundaries` |
| `US-AGENT-SPAWNER-R003` | **The skill has three failure recovery cases.** Rows: `US-AGENT-SPAWNER-R003.1` to `.3`. Depends: US-AGENT-SPAWNER-R003.1, US-AGENT-SPAWNER-R003.2, US-AGENT-SPAWNER-R003.3. | Every child row. |
| `US-AGENT-SPAWNER-R003.1` | **Recovery: unknown provider or model.** Pick an id from the AgentConfig catalog or omit the flags. Depends: none. | `tests/test_agent_spawner.py::test_recovery_unknown_model` |
| `US-AGENT-SPAWNER-R003.2` | **Recovery: unrecognized argument.** Remove retired flags and configure through AgentConfig and XDG. Depends: none. | `tests/test_agent_spawner.py::test_recovery_unrecognized_arg` |
| `US-AGENT-SPAWNER-R003.3` | **Recovery: no MCP tools.** Set MCP_CONFIG or MCP_URL in AgentConfig and re-run. Depends: none. | `tests/test_agent_spawner.py::test_recovery_no_mcp` |
