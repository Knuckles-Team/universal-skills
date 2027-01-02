# US-FACTOR-MODEL-PROJECT requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_factor_model_project.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-FACTOR-MODEL-PROJECT-R001` | **The workflow invokes six steps across data-science-mcp, statsmodels, GitHub, and graph_write.** Rows: `US-FACTOR-MODEL-PROJECT-R001.1` to `.6`. Depends: US-FACTOR-MODEL-PROJECT-R001.1, US-FACTOR-MODEL-PROJECT-R001.2, US-FACTOR-MODEL-PROJECT-R001.3, US-FACTOR-MODEL-PROJECT-R001.4, US-FACTOR-MODEL-PROJECT-R001.5, US-FACTOR-MODEL-PROJECT-R001.6. | Every child row. |
| `US-FACTOR-MODEL-PROJECT-R001.1` | **Step 1: fetch-french-factors.** Agent: quant_researcher. Tool: data-science-mcp. Download Fama-French 3-factor data. Verify that factor-returns has Mkt-RF, SMB, HML and RF columns. Depends: none. | `tests/test_factor_model_project.py::test_step1_french` |
| `US-FACTOR-MODEL-PROJECT-R001.2` | **Step 2: fetch-returns.** Agent: quant_developer. Tool: data-science-mcp (yfinance). Verify that excess-returns equals returns minus RF. Depends: none. | `tests/test_factor_model_project.py::test_step2_returns` |
| `US-FACTOR-MODEL-PROJECT-R001.3` | **Step 3: regression.** Agent: quant_researcher. Tool: statsmodels (OLS). Verify that factor-loadings includes coefficients, t-stats and R-squared. Depends: none. | `tests/test_factor_model_project.py::test_step3_ols` |
| `US-FACTOR-MODEL-PROJECT-R001.4` | **Step 4: interpret.** Verify that factor-interpretation states the market, size and value tilt. Depends: none. | `tests/test_factor_model_project.py::test_step4_interpret` |
| `US-FACTOR-MODEL-PROJECT-R001.5` | **Step 5: publish.** Agent: quant_developer. Tool: GitHub. Verify that github-repo-url loads. Depends: none. | `tests/test_factor_model_project.py::test_step5_github` |
| `US-FACTOR-MODEL-PROJECT-R001.6` | **Step 6: KG persistence.** Tool: graph_write. Verify that graph_query returns the project node. Depends: none. | `tests/test_factor_model_project.py::test_step6_persist` |
| `US-FACTOR-MODEL-PROJECT-R002` | **The workflow verifies output at each step.** Every step has a verify clause. Depends: none. | `tests/test_factor_model_project.py::test_verifications` |
| `US-FACTOR-MODEL-PROJECT-R003` | **The workflow has three failure recovery cases.** Rows: `US-FACTOR-MODEL-PROJECT-R003.1` to `.3`. Depends: US-FACTOR-MODEL-PROJECT-R003.1, US-FACTOR-MODEL-PROJECT-R003.2, US-FACTOR-MODEL-PROJECT-R003.3. | Every child row. |
| `US-FACTOR-MODEL-PROJECT-R003.1` | **Recovery: date indices do not align.** Resample the returns to monthly frequency before regression. Depends: none. | `tests/test_factor_model_project.py::test_recovery_date_alignment` |
| `US-FACTOR-MODEL-PROJECT-R003.2` | **Recovery: regression has very low R-squared.** Check the asset ticker and sample window, report the result honestly. Depends: none. | `tests/test_factor_model_project.py::test_recovery_ols` |
| `US-FACTOR-MODEL-PROJECT-R003.3` | **Recovery: GitHub publish fails.** Run `gh auth status` and choose an unused repo name before pushing again. Depends: none. | `tests/test_factor_model_project.py::test_recovery_github` |
