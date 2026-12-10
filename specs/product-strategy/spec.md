# US-PRODUCT-STRATEGY — Develop product vision, market positioning, and financial modeling

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `PRODUCT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/product-strategy/`
Part: skills.library — Skill library
Depends-on: PESTEL, SWOT, TAM/SAM/SOM, positioning frameworks, SaaS metrics.
Code: `tests/test_product_strategy.py`

## User Scanners & Testing

### User Story 1 - Define strategic direction and economic viability of product initiatives (Priority: P1)

A product strategist needs to develop product vision, market positioning, and financial modeling: PESTEL/SWOT analysis, TAM/SAM/SOM calculation, market positioning definition, and SaaS financial diagnostics.

**Acceptance Scanners**.

1. **Given** a product initiative, ** When** the strategist loads product-strategy, ** Then** it runs PESTEL analysis (Political/Regulatory, Economic, Social/Trends, Technological, Environmental), runs SWOT analysis (Strengths, Weaknesses, Opportunities, Threats), calculates TAM/SAM/SOM, defines market positioning, and creates SaaS financial diagnostics (MRR/ARR/churn/LTV/CAC metrics).

## Edge Cases

- Data unavailable: note assumptions and continue.
- Market analysis fails: try different data sources.
- Financial model fails: check assumptions and retry.

## Requirements

- **FR-001**: The workflow supports PESTEL, SWOT, TAM/SAM/SOM, positioning, and SaaS metrics. Rows: `US-PRODUCT-STRATEGY-R001`, `US-PRODUCT-STRATEGY-R001.1` to `.5`.
- **FR-002**: The workflow enforces PESTEL covers all six factors. Rows: `US-PRODUCT-STRATEGY-R002`.
- **FR-003**: The workflow enforces TAM/SAM/SOM calculation. Rows: `US-PRODUCT-STRATEGY-R003`.

## Success Criteria

- **SC-001**: The workflow runs PESTEL, SWOT, TAM/SAM/SOM, positioning, and SaaS diagnostics. Rows: `US-PRODUCT-STRATEGY-R001.1` through `.5`.
- **SC-002**: PESTEL covers all six factors. Rows: `US-PRODUCT-STRATEGY-R002`.

## Assumptions

- Market and financial data are available or can be estimated.

## Why a new spec

No spec owns the product-strategy skill that develops product vision, market positioning, and financial modeling.

## Scope and interfaces

In scope: the product-strategy skill and its analysis frameworks.

Out of scope: the individual product initiatives, the market data, and the financial models.
