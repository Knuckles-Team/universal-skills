# US-FACTOR-MODEL-PROJECT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-FACTOR-MODEL-PROJECT-R001` | Every child row. | See each child. |
| T-002 | `US-FACTOR-MODEL-PROJECT-R001.1` | `tests/test_factor_model_project.py::test_step1_french` | The skill calls data-science-mcp for Fama-French factors. The test verifies Mkt-RF, SMB, HML, RF columns. |
| T-003 | `US-FACTOR-MODEL-PROJECT-R001.2` | `tests/test_factor_model_project.py::test_step2_returns` | The skill calls data-science-mcp (yfinance) for returns. The test verifies excess-returns = returns - RF. |
| T-004 | `US-FACTOR-MODEL-PROJECT-R001.3` | `tests/test_factor_model_project.py::test_step3_ols` | The skill calls statsmodels (OLS) for regression. The test verifies coefficients, t-stats, R-squared. |
| T-005 | `US-FACTOR-MODEL-PROJECT-R001.4` | `tests/test_factor_model_project.py::test_step4_interpret` | The skill interprets loadings. The test verifies market, size, value tilt statements. |
| T-006 | `US-FACTOR-MODEL-PROJECT-R001.5` | `tests/test_factor_model_project.py::test_step5_github` | The skill publishes to GitHub. The test verifies github-repo-url. |
| T-007 | `US-FACTOR-MODEL-PROJECT-R001.6` | `tests/test_factor_model_project.py::test_step6_persist` | The skill persists to KG via graph_write. The test verifies graph_query returns project node. |
| T-008 | `US-FACTOR-MODEL-PROJECT-R002` | `tests/test_factor_model_project.py::test_verifications` | The skill text contains a verify clause for each of the six steps. |
| T-009 | `US-FACTOR-MODEL-PROJECT-R003` | Every child row. | See each child. |
| T-010 | `US-FACTOR-MODEL-PROJECT-R003.1` | `tests/test_factor_model_project.py::test_recovery_date_alignment` | The failure recovery table has a row for misaligned date indices with concrete recovery (resample the returns to monthly frequency). |
| T-011 | `US-FACTOR-MODEL-PROJECT-R003.2` | `tests/test_factor_model_project.py::test_recovery_ols` | The failure recovery table has a row for low R-squared with concrete recovery (check ticker and sample window, report the result honestly). |
| T-012 | `US-FACTOR-MODEL-PROJECT-R003.3` | `tests/test_factor_model_project.py::test_recovery_github` | The failure recovery table has a row for GitHub failure with concrete recovery (correct repo name). |
