# US-AUTOMATED-TEARSHEET — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-AUTOMATED-TEARSHEET-R001` | Every child row. | See each child. |
| T-002 | `US-AUTOMATED-TEARSHEET-R001.1` | `tests/test_automated_tearsheet.py::test_step0_ingest` | The skill invokes `$quant-data-ingest` with universe and date range. The test verifies the step and expected output `normalized_market_dataset`. |
| T-003 | `US-AUTOMATED-TEARSHEET-R001.2` | `tests/test_automated_tearsheet.py::test_step1_backtest` | The skill invokes `$qlib-backtester` with normalized_market_dataset and strategy definition. The test verifies the step and output `backtest_report`. |
| T-004 | `US-AUTOMATED-TEARSHEET-R001.3` | `tests/test_automated_tearsheet.py::test_step2_tearsheet` | The skill invokes `$document-converter` with backtest_report. The test verifies the step and output `tearsheet_document`. |
| T-005 | `US-AUTOMATED-TEARSHEET-R002` | `tests/test_automated_tearsheet.py::test_forbids_live_trades` | The skill output section contains "Do not place or recommend live trades". |
| T-006 | `US-AUTOMATED-TEARSHEET-R003` | Every child row. | See each child. |
| T-007 | `US-AUTOMATED-TEARSHEET-R003.1` | `tests/test_automated_tearsheet.py::test_recovery_missing_instruments` | The failure recovery table has a row for missing instruments with concrete recovery (correct ticker list, re-run Step 0). |
| T-008 | `US-AUTOMATED-TEARSHEET-R003.2` | `tests/test_automated_tearsheet.py::test_recovery_backtest_error` | The failure recovery table has a row for backtest errors with concrete recovery (add fields, re-run Step 1). |
| T-009 | `US-AUTOMATED-TEARSHEET-R003.3` | `tests/test_automated_tearsheet.py::test_recovery_metrics_diff` | The failure recovery table has a row for metric mismatch with concrete recovery (re-run document-converter). |
| T-010 | `US-AUTOMATED-TEARSHEET-R004` | `tests/test_automated_tearsheet.py::test_declares_specialists_and_mode` | The frontmatter has `skill_type: workflow`, `agent`, `team_config` with `specialist_ids` and `execution_mode`. |
