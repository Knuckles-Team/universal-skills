# US-SALES-TAX-PREPARATION — Compute taxable sales and prepare return worksheets without filing

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `BUSINESS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/sales-tax-preparation/`
Part: skills.library — Skill library
Depends-on: arbora act/op, erpnext-accounting, legal-peripherals-entity-compliance-tracker.
Code: `tests/test_sales_tax_preparation.py`

## User Scanners & Testing

### User Story 1 - Compute taxable sales and prepare return worksheet without filing (Priority: P1)

An operator needs to compute taxable sales per period and jurisdiction from the ERP, prepare the return worksheet, and stop before filing or paying. The legal filing gate prevents filing or payment without a grant.

**Acceptance Scanners**.

1. **Given** a filing period, ** When** the operator loads sales-tax-preparation, ** Then** it reads the filing period from the profile (act op=erp.read_taxable_sales, returns taxable base per jurisdiction), computes tax per jurisdiction (act op=tax.compute_per_jurisdiction, returns computed tax amounts), prepares the return worksheet (act op=tax.prepare_worksheet, returns worksheet data), and stops before filing/payment (legal filing gate prevents either action).

## Edge Cases

- Taxable sales read fails: retry with different period.
- Tax computation fails: check tax rates and retry.
- Worksheet preparation fails: fix input data and retry.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-SALES-TAX-PREPARATION-R001`, `US-SALES-TAX-PREPARATION-R001.1` to `.4`.
- **FR-002**: The workflow enforces the legal filing gate before filing or payment. Rows: `US-SALES-TAX-PREPARATION-R002`.
- **FR-003**: The workflow stops before filing or payment. Rows: `US-SALES-TAX-PREPARATION-R003`.

## Success Criteria

- **SC-001**: The workflow reads taxable sales, computes tax, and prepares the worksheet. Rows: `US-SALES-TAX-PREPARATION-R001.1` through `.4`.
- **SC-002**: Legal filing gate enforces before filing or payment. Rows: `US-SALES-TAX-PREPARATION-R002`.

## Assumptions

- The arbora MCP server is accessible.
- ERPNext accounting and legal peripherals are configured.

## Why a new spec

No spec owns the sales-tax-preparation skill that computes taxable sales and prepares return worksheets.

## Scope and interfaces

In scope: the sales-tax-preparation skill and its four steps.

Out of scope: the individual tax filings, the arbora act/op calls, and the ERPNext system.
