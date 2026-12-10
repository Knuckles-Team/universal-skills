# US-QUANT-CAREER-ROADMAP — Zero-to-hired quant career roadmap as executable DAG

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/quant-career-roadmap/`
Part: skills.library — Skill library
Depends-on: quant-career-docs, quant_developer, quant_researcher, quant_trader, risk_analyst (role specialists).
Code: `tests/test_quant_career_roadmap.py`

## User Scenarios & Testing

### User Story 1 - Execute zero-to-hired quant career roadmap (Priority: P1)

A learner needs the full path from zero to a quant job — no PhD required. The workflow sequences seven phases: math + Python foundations, finance fundamentals, first backtested strategy, ML for finance, the five-project GitHub portfolio, certifications, and the remote job search.

**Acceptance Scenarios**.

1. **Given** a learner, **When** the quant-career-mentor loads quant-career-roadmap, **Then** it builds math foundations and Python stack (quant-career-docs, verifies math-readiness and python-fluency), learns finance fundamentals (verifies finance-vocabulary), builds a leak-free first backtest (verifies Sharpe/max drawdown/failure regimes), builds portfolio projects with ML (verifies github-portfolio with 3+ projects with README/metrics/what-didn't-work), pursues certifications and runs job search (verifies offers-and-interview-readiness), and persists progress as nodes (graph_write, graph_query returns linked projects).

### User Story 2 - Enforce honest analysis (Priority: P1)

The non-negotiable standard throughout is honest analysis: always report Sharpe, max drawdown, and failure regimes.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads it, **Then** it finds the explicit "honest analysis" requirement with Sharpe, max drawdown, and failure regimes.

## Edge Cases

- Math readiness not met: retry with different resources.
- First backtest fails: check for lookahead bias and retry.
- Job search yields no results: expand target roles.

## Requirements

- **FR-001**: The workflow invokes six phases across five role specialists. Rows: `US-QUANT-CAREER-ROADMAP-R001`, `US-QUANT-CAREER-ROADMAP-R001.1` to `.6`.
- **FR-002**: The workflow enforces honest analysis throughout. Rows: `US-QUANT-CAREER-ROADMAP-R002`.
- **FR-003**: The workflow persists progress to the KG. Rows: `US-QUANT-CAREER-ROADMAP-R003`.

## Success Criteria

- **SC-001**: The workflow completes all seven phases. Rows: `US-QUANT-CAREER-ROADMAP-R001.1` through `.6`.
- **SC-002**: Honest analysis (Sharpe, max drawdown, failure regimes) is reported. Rows: `US-QUANT-CAREER-ROADMAP-R002`.

## Assumptions

- quant-career-docs is available.
- quant_developer, quant_researcher, quant_trader, risk_analyst specialists are available.
- graph_write/graph_query is available.

## Why a new spec

No spec owns the quant-career-roadmap workflow that sequences the zero-to-hired quant career path.

## Scope and interfaces

In scope: the quant-career-roadmap workflow skill and its six phases across five role specialists.

Out of scope: the individual learning resources, the quant role job market, and the graph database.
