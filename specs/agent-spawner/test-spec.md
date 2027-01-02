# US-AGENT-SPAWNER — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-AGENT-SPAWNER-R001` | Every child row. | See each child. |
| T-002 | `US-AGENT-SPAWNER-R001.1` | `tests/test_agent_spawner.py::test_step1_help` | The skill text invokes spawn_agent.py with --help. The test verifies --prompt, --provider, --model-id options are documented. |
| T-003 | `US-AGENT-SPAWNER-R001.2` | `tests/test_agent_spawner.py::test_step2_spawn` | The skill invokes spawn_agent.py with --prompt. The test verifies the bounded prompt usage pattern. |
| T-004 | `US-AGENT-SPAWNER-R001.3` | `tests/test_agent_spawner.py::test_step3_provider` | The skill invokes spawn_agent.py with --provider and --model-id. The test verifies provider/model selection from the deployment catalog. |
| T-005 | `US-AGENT-SPAWNER-R002` | `tests/test_agent_spawner.py::test_security_boundaries` | The skill text contains no credential arguments. It references AgentConfig, MCP isolation, and XDG configuration. |
| T-006 | `US-AGENT-SPAWNER-R003` | Every child row. | See each child. |
| T-007 | `US-AGENT-SPAWNER-R003.1` | `tests/test_agent_spawner.py::test_recovery_unknown_model` | The failure recovery table has a row for unknown model with concrete recovery (pick id from catalog). |
| T-008 | `US-AGENT-SPAWNER-R003.2` | `tests/test_agent_spawner.py::test_recovery_unrecognized_arg` | The failure recovery table has a row for unrecognized argument with concrete recovery (remove retired flags). |
| T-009 | `US-AGENT-SPAWNER-R003.3` | `tests/test_agent_spawner.py::test_recovery_no_mcp` | The failure recovery table has a row for no MCP tools with concrete recovery (set MCP_CONFIG/MCP_URL). |

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `US-AGENT-SPAWNER-R001.1` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-AGENT-SPAWNER-R003.1`, `US-AGENT-SPAWNER-R003.2`, `US-AGENT-SPAWNER-R003.3` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-AGENT-SPAWNER-R001.2` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-AGENT-SPAWNER-R003.1`, `US-AGENT-SPAWNER-R003.2`, `US-AGENT-SPAWNER-R003.3` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-AGENT-SPAWNER-R001.3` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-AGENT-SPAWNER-R003.1`, `US-AGENT-SPAWNER-R003.2`, `US-AGENT-SPAWNER-R003.3` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-AGENT-SPAWNER-R002` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-AGENT-SPAWNER-R003.1`, `US-AGENT-SPAWNER-R003.2`, `US-AGENT-SPAWNER-R003.3` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-AGENT-SPAWNER-R003.1` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-AGENT-SPAWNER-R003.1` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-AGENT-SPAWNER-R003.2` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-AGENT-SPAWNER-R003.2` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-AGENT-SPAWNER-R003.3` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-AGENT-SPAWNER-R003.3` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
