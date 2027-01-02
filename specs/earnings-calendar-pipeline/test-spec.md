# US-EARNINGS-CALENDAR-PIPELINE — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-EARNINGS-CALENDAR-PIPELINE-R001` | Every child row. | See each child. |
| T-002 | `US-EARNINGS-CALENDAR-PIPELINE-R001.1` | `tests/test_earnings_calendar_pipeline.py::test_step0_web_search` | The skill invokes web-search with ticker universe and lookahead. The test verifies earnings_date_source_packet output. |
| T-003 | `US-EARNINGS-CALENDAR-PIPELINE-R001.2` | `tests/test_earnings_calendar_pipeline.py::test_step1_ingest` | The skill invokes quant-data-ingest with earnings_date_source_packet. The test verifies normalized_earnings_calendar in Timeseries Memory. |
| T-004 | `US-EARNINGS-CALENDAR-PIPELINE-R002` | `tests/test_earnings_calendar_pipeline.py::test_scope_boundaries` | The skill output section contains "Does not forecast surprises or trade around the dates." |
| T-005 | `US-EARNINGS-CALENDAR-PIPELINE-R003` | Every child row. | See each child. |
| T-006 | `US-EARNINGS-CALENDAR-PIPELINE-R003.1` | `tests/test_earnings_calendar_pipeline.py::test_recovery_no_date` | The failure recovery table has a row for no date with concrete recovery (widen lookahead, search IR page). |
| T-007 | `US-EARNINGS-CALENDAR-PIPELINE-R003.2` | `tests/test_earnings_calendar_pipeline.py::test_recovery_mixed_dates` | The failure recovery table has a row for mixed date formats with concrete recovery (normalize to ISO 8601). |
| T-008 | `US-EARNINGS-CALENDAR-PIPELINE-R003.3` | `tests/test_earnings_calendar_pipeline.py::test_recovery_scope_creep` | The failure recovery table has a row for scope creep with concrete recovery (decline extra scope). |
| T-009 | `US-EARNINGS-CALENDAR-PIPELINE-R004` | `tests/test_earnings_calendar_pipeline.py::test_declares_specialists_and_mode` | The frontmatter has skill_type: workflow, agent, team_config with specialist_ids and execution_mode. |

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `US-EARNINGS-CALENDAR-PIPELINE-R001.1` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-EARNINGS-CALENDAR-PIPELINE-R003.1`, `US-EARNINGS-CALENDAR-PIPELINE-R003.2`, `US-EARNINGS-CALENDAR-PIPELINE-R003.3` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-EARNINGS-CALENDAR-PIPELINE-R001.2` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-EARNINGS-CALENDAR-PIPELINE-R003.1`, `US-EARNINGS-CALENDAR-PIPELINE-R003.2`, `US-EARNINGS-CALENDAR-PIPELINE-R003.3` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-EARNINGS-CALENDAR-PIPELINE-R002` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-EARNINGS-CALENDAR-PIPELINE-R003.1`, `US-EARNINGS-CALENDAR-PIPELINE-R003.2`, `US-EARNINGS-CALENDAR-PIPELINE-R003.3` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-EARNINGS-CALENDAR-PIPELINE-R003.1` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-EARNINGS-CALENDAR-PIPELINE-R003.1` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-EARNINGS-CALENDAR-PIPELINE-R003.2` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-EARNINGS-CALENDAR-PIPELINE-R003.2` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-EARNINGS-CALENDAR-PIPELINE-R003.3` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-EARNINGS-CALENDAR-PIPELINE-R003.3` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
| `US-EARNINGS-CALENDAR-PIPELINE-R004` | n/a: the skill text parses no input of its own | n/a: each tool or skill it names reports its own absence | n/a: the skill text starts no shared writer | `US-EARNINGS-CALENDAR-PIPELINE-R003.1`, `US-EARNINGS-CALENDAR-PIPELINE-R003.2`, `US-EARNINGS-CALENDAR-PIPELINE-R003.3` | n/a: the skill keeps no state of its own | n/a: limits belong to the tools it calls | n/a: permissions belong to the tools it calls | n/a: skill text with no stored data |
