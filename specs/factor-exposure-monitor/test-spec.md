# US-FACTOR-EXPOSURE-MONITOR — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-FACTOR-EXPOSURE-MONITOR-R001` | Every child row. | See each child. |
| T-002 | `US-FACTOR-EXPOSURE-MONITOR-R001.1` | `tests/test_factor_exposure_monitor.py::test_step0_ingest` | The skill invokes quant-data-ingest for the portfolio universe. The test verifies normalized_market_dataset output. |
| T-003 | `US-FACTOR-EXPOSURE-MONITOR-R001.2` | `tests/test_factor_exposure_monitor.py::test_step1_exposure` | The skill invokes qlib-backtester with normalized_market_dataset and the factor set. The test verifies factor_exposure_report output. |
| T-004 | `US-FACTOR-EXPOSURE-MONITOR-R002` | `tests/test_factor_exposure_monitor.py::test_scope_boundaries` | The skill output section states it does not discover new factors or place trades. |
| T-005 | `US-FACTOR-EXPOSURE-MONITOR-R003` | Every child row. | See each child. |
| T-006 | `US-FACTOR-EXPOSURE-MONITOR-R003.1` | `tests/test_factor_exposure_monitor.py::test_recovery_missing_instruments` | The failure recovery table has a row for missing instruments with concrete recovery (correct ticker list, re-run Step 0). |
| T-007 | `US-FACTOR-EXPOSURE-MONITOR-R003.2` | `tests/test_factor_exposure_monitor.py::test_recovery_backtest_fail` | The failure recovery table has a row for backtest fail with concrete recovery (verify definitions, re-run Step 1). |
| T-008 | `US-FACTOR-EXPOSURE-MONITOR-R003.3` | `tests/test_factor_exposure_monitor.py::test_recovery_scope_creep` | The failure recovery table has a row for scope creep with concrete recovery (decline extra scope). |
| T-009 | `US-FACTOR-EXPOSURE-MONITOR-R004` | `tests/test_factor_exposure_monitor.py::test_declares_specialists_and_mode` | The frontmatter has skill_type: workflow, agent, team_config with specialist_ids and execution_mode. |

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `US-FACTOR-EXPOSURE-MONITOR-R001.1` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-FACTOR-EXPOSURE-MONITOR-R003.1`, `US-FACTOR-EXPOSURE-MONITOR-R003.2`, `US-FACTOR-EXPOSURE-MONITOR-R003.3` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-FACTOR-EXPOSURE-MONITOR-R001.2` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-FACTOR-EXPOSURE-MONITOR-R003.1`, `US-FACTOR-EXPOSURE-MONITOR-R003.2`, `US-FACTOR-EXPOSURE-MONITOR-R003.3` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-FACTOR-EXPOSURE-MONITOR-R002` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-FACTOR-EXPOSURE-MONITOR-R003.1`, `US-FACTOR-EXPOSURE-MONITOR-R003.2`, `US-FACTOR-EXPOSURE-MONITOR-R003.3` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-FACTOR-EXPOSURE-MONITOR-R003.1` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-FACTOR-EXPOSURE-MONITOR-R003.1` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-FACTOR-EXPOSURE-MONITOR-R003.2` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-FACTOR-EXPOSURE-MONITOR-R003.2` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-FACTOR-EXPOSURE-MONITOR-R003.3` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-FACTOR-EXPOSURE-MONITOR-R003.3` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-FACTOR-EXPOSURE-MONITOR-R004` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-FACTOR-EXPOSURE-MONITOR-R003.1`, `US-FACTOR-EXPOSURE-MONITOR-R003.2`, `US-FACTOR-EXPOSURE-MONITOR-R003.3` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
