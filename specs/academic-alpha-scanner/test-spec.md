# US-ACADEMIC-ALPHA-SCANNER — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-ACADEMIC-ALPHA-SCANNER-R001` | Every child row. | See each child. |
| T-002 | `US-ACADEMIC-ALPHA-SCANNER-R001.1` | `tests/test_academic_alpha_scanner.py::test_step0_scholarx` | The skill text invokes `$scholarx-operations` with workflow inputs. The test verifies the step is present and the expected output `paper_source_packet` is stated. |
| T-003 | `US-ACADEMIC-ALPHA-SCANNER-R001.2` | `tests/test_academic_alpha_scanner.py::test_step1_citation_audit` | The skill invokes `$citation-auditor` on `paper_source_packet`. The test verifies the step is present and the expected output `evidence_audit` is stated. |
| T-004 | `US-ACADEMIC-ALPHA-SCANNER-R001.3` | `tests/test_academic_alpha_scanner.py::test_step2_factor_extraction` | The skill invokes `$factor-hypothesis-extractor` with `paper_source_packet` and `evidence_audit`. The test verifies the step and output `candidate_factor_hypotheses`. |
| T-005 | `US-ACADEMIC-ALPHA-SCANNER-R001.4` | `tests/test_academic_alpha_scanner.py::test_step3_data_ingest` | The skill invokes `$quant-data-ingest` with `candidate_factor_hypotheses`. The test verifies the step and output `normalized_market_dataset`. |
| T-006 | `US-ACADEMIC-ALPHA-SCANNER-R001.5` | `tests/test_academic_alpha_scanner.py::test_step4_backtest` | The skill invokes `$qlib-backtester` with the hypotheses and dataset. The test verifies the step and output `backtest_report`. |
| T-007 | `US-ACADEMIC-ALPHA-SCANNER-R002` | `tests/test_academic_alpha_scanner.py::test_forbids_live_trades` | The skill output section contains "Do not place or recommend live trades" or equivalent prohibition. |
| T-008 | `US-ACADEMIC-ALPHA-SCANNER-R003` | Every child row. | See each child. |
| T-009 | `US-ACADEMIC-ALPHA-SCANNER-R003.1` | `tests/test_academic_alpha_scanner.py::test_recovery_empty_papers` | The failure recovery table contains a row for empty `paper_source_packet` with concrete recovery (widen date range or drop source filter). |
| T-010 | `US-ACADEMIC-ALPHA-SCANNER-R003.2` | `tests/test_academic_alpha_scanner.py::test_recovery_no_evidence` | The failure recovery table contains a row for hypotheses lacking evidence links with concrete recovery (drop unsupported papers). |
| T-011 | `US-ACADEMIC-ALPHA-SCANNER-R003.3` | `tests/test_academic_alpha_scanner.py::test_recovery_missing_instruments` | The failure recovery table contains a row for dataset missing instruments with concrete recovery (correct ticker list, re-run Step 3). |
| T-012 | `US-ACADEMIC-ALPHA-SCANNER-R003.4` | `tests/test_academic_alpha_scanner.py::test_recovery_backtest_fail` | The failure recovery table contains a row for backtest failing with concrete recovery (re-ingest with correct frequency). |
| T-013 | `US-ACADEMIC-ALPHA-SCANNER-R004` | `tests/test_academic_alpha_scanner.py::test_declares_specialists_and_mode` | The frontmatter has `skill_type: workflow`, `agent`, `team_config` with `specialist_ids` and `execution_mode`. |
