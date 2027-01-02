# US-FACTOR-MODEL-PROJECT — Fama-French 3-factor portfolio project

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `MERISTEM-ORCH-R001`.

## Delivery mapping

Component: `universal_skills/skills/factor-model-project/`
Depends-on: data-science-mcp, statsmodels, yfinance, GitHub, graph_write.
Code: `tests/test_factor_model_project.py`

## User Scenarios & Testing

### User Story 1 - Replicate Fama-French 3-factor model (Priority: P1)

A quant researcher needs to replicate the Fama-French 3-factor model (market beta, size, value). The workflow fetches factor data from Kenneth French's website, pulls asset returns, runs OLS regression, interprets loadings, publishes to GitHub, and persists to the KG.

**Acceptance Scenarios**:.

1. **Given** a portfolio, **When** the quant_researcher loads factor-model-project, **Then** it calls data-science-mcp (fetch French factors), data-science-mcp (pull returns), statsmodels (OLS), interpret, GitHub publish, and graph_write in order, and returns factor-loadings, factor-interpretation, github-repo-url, and project node.

### User Story 2 - Verify each regression step (Priority: P1)

Every step verifies its output before proceeding to the next.

The researcher needs each step verified, so a bad result does not reach the next step.

**Acceptance Scenarios**:.

1. **Given** factor data from Kenneth French's website, **When** the workflow runs Step 1, **Then** it verifies factor-returns has Mkt-RF, SMB, HML and RF columns with an aligned date index.
2. **Given** asset returns from yfinance, **When** the workflow runs Step 2, **Then** it verifies excess-returns equals returns minus RF and covers the same dates.
3. **Given** OLS regression, **When** the workflow runs Step 3, **Then** it verifies factor-loadings includes coefficients, t-stats and R-squared.
4. **Given** interpretation, **When** the workflow runs Step 4, **Then** it verifies factor-interpretation states the market, size and value tilt.
5. **Given** GitHub repo, **When** the workflow runs Step 5, **Then** it verifies github-repo-url loads.
6. **Given** KG persistence, **When** the workflow runs Step 6, **Then** it verifies graph_query returns the project node.

### User Story 3 - Recover from common failures (Priority: P2)

The workflow declares three failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:.

1. **Given** French factors download fails, **When** the workflow detects this, **Then** it retries the download from an alternative mirror.
2. **Given** OLS regression fails (collinearity), **When** the workflow detects this, **Then** it drops one of the collinear factors and re-runs Step 3.
3. **Given** GitHub publish fails, **When** the workflow detects this, **Then** it retries with a corrected repo name.

### User Story 4 - Run as a sequential DAG with arbora offload (Priority: P2)

The workflow runs as a dependency-ordered sequence with arbora offload.

The person who runs it needs a declared step order with or without arbora, so results do not depend on where it runs.

**Acceptance Scenarios**:.

1. **Given** arbora reachable, **When** the workflow runs, **Then** it offloads to `graph_orchestrate action=execute_workflow`.
2. **Given** arbora not reachable, **When** the workflow runs natively, **Then** Steps run in dependency order sequentially.

## Edge Cases

- French factors download fails: the recovery retries from an alternative mirror.
- OLS regression fails (collinearity): the recovery drops a collinear factor.
- GitHub publish fails: the recovery retries with a corrected repo name.

## Requirements

- **FR-001**: The workflow invokes six steps across data-science-mcp, statsmodels, GitHub, and graph_write. Rows: `US-FACTOR-MODEL-PROJECT-R001`, `US-FACTOR-MODEL-PROJECT-R001.1` to `.6`.
- **FR-002**: The workflow verifies output at each step. Rows: `US-FACTOR-MODEL-PROJECT-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-FACTOR-MODEL-PROJECT-R003`, `US-FACTOR-MODEL-PROJECT-R003.1` to `.3`.

## Success Criteria

- **SC-001**: The workflow calls all six steps in the correct order. Rows: `US-FACTOR-MODEL-PROJECT-R001.1` through `.6`.
- **SC-002**: Every step has a verification clause. Rows: `US-FACTOR-MODEL-PROJECT-R002`.
- **SC-003**: All three failure recovery cases are present. Rows: `US-FACTOR-MODEL-PROJECT-R003.1` through `.3`.

## Assumptions

- The quant_researcher agent is available to run this workflow.
- data-science-mcp, statsmodels, yfinance, and GitHub API are accessible.
- The arbora graph_orchestrate interface is available.
- Kenneth French's website is accessible for factor data download.

## Why a new spec

No spec owns the factor-model-project workflow that replicates the Fama-French 3-factor model end-to-end.

## Scope and interfaces

In scope: the factor-model-project workflow skill and its six steps across multiple tools.

Out of scope: the data-science-mcp server, the statsmodels library, the GitHub API, and the graph_write implementation.
