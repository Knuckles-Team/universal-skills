# US-ALPHA-FACTOR-MINING — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-ALPHA-FACTOR-MINING-R001` | Every child row. | See each child. |
| T-002 | `US-ALPHA-FACTOR-MINING-R001.1` | `tests/test_alpha_factor_mining.py::test_step1_technical` | The skill invokes data-fetcher with graph_query, sx_search. The test verifies technical-factors output (momentum, RSI, mean-reversion). |
| T-003 | `US-ALPHA-FACTOR-MINING-R001.2` | `tests/test_alpha_factor_mining.py::test_step2_fundamental` | The skill invokes compute-engine with graph_analyze. The test verifies fundamental-factors output (PE, debt-to-equity, gross margin). |
| T-004 | `US-ALPHA-FACTOR-MINING-R001.3` | `tests/test_alpha_factor_mining.py::test_step3_sentiment` | The skill invokes risk-assessor with graph_query, graph_analyze. The test verifies sentiment-factors output (score per instrument/date). |
| T-005 | `US-ALPHA-FACTOR-MINING-R001.4` | `tests/test_alpha_factor_mining.py::test_step4_fusion` | The skill invokes report-generator with graph_write, document_tools. The test verifies optimized-portfolio-weights output. |
| T-006 | `US-ALPHA-FACTOR-MINING-R001.5` | `tests/test_alpha_factor_mining.py::test_step5_persist` | The skill invokes report-generator with graph_write. The test verifies KG persistence. |
| T-007 | `US-ALPHA-FACTOR-MINING-R002` | `tests/test_alpha_factor_mining.py::test_declares_specialists_and_tools` | The frontmatter has skill_type: workflow, parallel execution_mode, specialist_ids with tool_assignments. |
| T-008 | `US-ALPHA-FACTOR-MINING-R003` | Every child row. | See each child. |
| T-009 | `US-ALPHA-FACTOR-MINING-R003.1` | `tests/test_alpha_factor_mining.py::test_recovery_empty_factor` | The failure recovery table has a row for empty factor with concrete recovery (narrow universe, re-run). |
| T-010 | `US-ALPHA-FACTOR-MINING-R003.2` | `tests/test_alpha_factor_mining.py::test_recovery_collinearity` | The failure recovery table has a row for collinearity with concrete recovery (drop weaker factor). |
| T-011 | `US-ALPHA-FACTOR-MINING-R003.3` | `tests/test_alpha_factor_mining.py::test_recovery_infeasible` | The failure recovery table has a row for infeasible weights with concrete recovery (relax risk budget). |
| T-012 | `US-ALPHA-FACTOR-MINING-R003.4` | `tests/test_alpha_factor_mining.py::test_recovery_kg_write` | The failure recovery table has a row for KG write rejected with concrete recovery (add missing fields). |
| T-013 | `US-ALPHA-FACTOR-MINING-R004` | `tests/test_alpha_factor_mining.py::test_fuses_and_optimizes` | The skill text contains correlation testing and mean-variance optimization. |
