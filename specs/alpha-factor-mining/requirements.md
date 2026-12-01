# US-ALPHA-FACTOR-MINING requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_alpha_factor_mining.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-ALPHA-FACTOR-MINING-R001` | **The workflow invokes five steps with specialist agents in DAG order.** Rows: `US-ALPHA-FACTOR-MINING-R001.1` to `.5`. | Every child row. |
| `US-ALPHA-FACTOR-MINING-R001.1` | **Step 1: Technical Alpha.** Agent: data-fetcher. Tools: graph_query, sx_search. Verify that technical-factors contains momentum, RSI and mean-reversion columns with no empty series. | `tests/test_alpha_factor_mining.py::test_step1_technical` |
| `US-ALPHA-FACTOR-MINING-R001.2` | **Step 2: Fundamental Alpha.** Agent: compute-engine. Tools: graph_analyze. Verify that fundamental-factors includes PE, debt-to-equity and gross margin. | `tests/test_alpha_factor_mining.py::test_step2_fundamental` |
| `US-ALPHA-FACTOR-MINING-R001.3` | **Step 3: Sentiment Alpha.** Agent: risk-assessor. Tools: graph_query, graph_analyze. Verify that sentiment-factors has a score per instrument and date. | `tests/test_alpha_factor_mining.py::test_step3_sentiment` |
| `US-ALPHA-FACTOR-MINING-R001.4` | **Step 4: Factor Fusion.** Agent: report-generator. Tools: graph_write, document_tools. Verify that optimized-portfolio-weights sum to target exposure and collinearity was removed. | `tests/test_alpha_factor_mining.py::test_step4_fusion` |
| `US-ALPHA-FACTOR-MINING-R001.5` | **Step 5: KG Persistence.** Agent: report-generator. Tools: graph_write. Verify that graph_query returns the optimized portfolio nodes. | `tests/test_alpha_factor_mining.py::test_step5_persist` |
| `US-ALPHA-FACTOR-MINING-R002` | **The workflow declares parallel execution_mode and four specialist agents with tool assignments.** | `tests/test_alpha_factor_mining.py::test_declares_specialists_and_tools` |
| `US-ALPHA-FACTOR-MINING-R003` | **The workflow has four failure recovery cases.** Rows: `US-ALPHA-FACTOR-MINING-R003.1` to `.4`. | Every child row. |
| `US-ALPHA-FACTOR-MINING-R003.1` | **Recovery: empty factor series.** Narrow the universe to instruments with data and re-run that factor's step. | `tests/test_alpha_factor_mining.py::test_recovery_empty_factor` |
| `US-ALPHA-FACTOR-MINING-R003.2` | **Recovery: fusion fails on collinearity.** Drop the weaker factor from fusion inputs and re-run Step 4. | `tests/test_alpha_factor_mining.py::test_recovery_collinearity` |
| `US-ALPHA-FACTOR-MINING-R003.3` | **Recovery: infeasible weights.** Relax the risk budget constraint and re-solve. | `tests/test_alpha_factor_mining.py::test_recovery_infeasible` |
| `US-ALPHA-FACTOR-MINING-R003.4` | **Recovery: KG write rejected.** Add the missing fields named in the Step 5 text and call graph_write again. | `tests/test_alpha_factor_mining.py::test_recovery_kg_write` |
| `US-ALPHA-FACTOR-MINING-R004` | **The workflow fuses three parallel factor sets and optimizes portfolio weights.** | `tests/test_alpha_factor_mining.py::test_fuses_and_optimizes` |
