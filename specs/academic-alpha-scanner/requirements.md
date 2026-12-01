# US-ACADEMIC-ALPHA-SCANNER requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_academic_alpha_scanner.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-ACADEMIC-ALPHA-SCANNER-R001` | **The workflow invokes exactly five specialist skills in order.** Rows: `US-ACADEMIC-ALPHA-SCANNER-R001.1` to `.5`. | Every child row. |
| `US-ACADEMIC-ALPHA-SCANNER-R001.1` | **Step 0: scholarx-operations.** Invoke `$scholarx-operations` with workflow inputs. Verify that `paper_source_packet` is non-empty and lists at least one paper with a source identifier. | `tests/test_academic_alpha_scanner.py::test_step0_scholarx` |
| `US-ACADEMIC-ALPHA-SCANNER-R001.2` | **Step 1: citation-auditor.** Invoke `$citation-auditor` on `paper_source_packet`. Verify that `evidence_audit` has a supported or unsupported verdict for every cited claim. | `tests/test_academic_alpha_scanner.py::test_step1_citation_audit` |
| `US-ACADEMIC-ALPHA-SCANNER-R001.3` | **Step 2: factor-hypothesis-extractor.** Invoke `$factor-hypothesis-extractor` with `paper_source_packet` and `evidence_audit`. Verify that each entry in `candidate_factor_hypotheses` cites a paper from the packet. | `tests/test_academic_alpha_scanner.py::test_step2_factor_extraction` |
| `US-ACADEMIC-ALPHA-SCANNER-R001.4` | **Step 3: quant-data-ingest.** Invoke `$quant-data-ingest` with `candidate_factor_hypotheses`. Verify that `normalized_market_dataset` covers the requested universe and date range. | `tests/test_academic_alpha_scanner.py::test_step3_data_ingest` |
| `US-ACADEMIC-ALPHA-SCANNER-R001.5` | **Step 4: qlib-backtester.** Invoke `$qlib-backtester` with the hypotheses and dataset. Verify that `backtest_report` states its assumptions and limitations and no live trade is recommended. | `tests/test_academic_alpha_scanner.py::test_step4_backtest` |
| `US-ACADEMIC-ALPHA-SCANNER-R002` | **The workflow forbids live trades.** The output section states "Do not place or recommend live trades". | `tests/test_academic_alpha_scanner.py::test_forbids_live_trades` |
| `US-ACADEMIC-ALPHA-SCANNER-R003` | **The workflow has four concrete failure recovery cases.** Rows: `US-ACADEMIC-ALPHA-SCANNER-R003.1` to `.4`. | Every child row. |
| `US-ACADEMIC-ALPHA-SCANNER-R003.1` | **Recovery: empty paper_source_packet.** If `paper_source_packet` is empty, widen the date range or drop a source filter and re-invoke scholarx-operations. | `tests/test_academic_alpha_scanner.py::test_recovery_empty_papers` |
| `US-ACADEMIC-ALPHA-SCANNER-R003.2` | **Recovery: hypotheses lack evidence links.** If evidence_audit rejected claims, drop unsupported papers and re-invoke factor-hypothesis-extractor. | `tests/test_academic_alpha_scanner.py::test_recovery_no_evidence` |
| `US-ACADEMIC-ALPHA-SCANNER-R003.3` | **Recovery: dataset misses instruments.** If quant-data-ingest could not resolve instruments, correct the ticker list and re-run Step 3. | `tests/test_academic_alpha_scanner.py::test_recovery_missing_instruments` |
| `US-ACADEMIC-ALPHA-SCANNER-R003.4` | **Recovery: backtest fails to start.** If normalized_market_dataset has gaps, re-ingest with the correct frequency and confirm the report lists the new date coverage. | `tests/test_academic_alpha_scanner.py::test_recovery_backtest_fail` |
| `US-ACADEMIC-ALPHA-SCANNER-R004` | **The workflow declares specialist_ids and execution_mode.** Frontmatter has `skill_type: workflow`, `agent`, `team_config` with `specialist_ids` and `execution_mode`. | `tests/test_academic_alpha_scanner.py::test_declares_specialists_and_mode` |
