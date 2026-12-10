# US-PROCUREMENT-REORDER — Compare stock to reorder points and draft purchase orders

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `BUSINESS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/procurement-reorder/`
Part: skills.library — Skill library
Depends-on: arbora act/op, erpnext-inventory, erpnext-accounting.
Code: `tests/test_procurement_reorder.py`

## User Scanners & Testing

### User Story 1 - Check stock levels and draft purchase orders at the money gate (Priority: P1)

An operator needs to compare stock to reorder points, watch supplier prices, draft purchase orders, and stop at the money gate. The money gate prevents submitting a purchase order without a grant.

**Acceptance Scanners**.

1. **Given** a set of items to check, ** When** the operator loads procurement-reorder, ** Then** it reads stock levels from the ERP (act op=inventory.read_stock, returns current stock for each item), compares stock to reorder points (act op=inventory.compare_reorder, returns items below reorder), watches supplier prices (act op=supplier.check_prices, returns price changes above threshold), and drafts purchase orders (act op=po.draft, returns draft PO — money gate prevents submission).

## Edge Cases

- Stock read fails: retry with different items list.
- Reorder compare fails: retry with different reorder points.
- PO draft fails: fix item data and retry.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-PROCUREMENT-REORDER-R001`, `US-PROCUREMENT-REORDER-R001.1` to `.4`.
- **FR-002**: The workflow enforces the money gate before submitting. Rows: `US-PROCUREMENT-REORDER-R002`.
- **FR-003**: The workflow watches for supplier price changes. Rows: `US-PROCUREMENT-REORDER-R003`.

## Success Criteria

- **SC-001**: The workflow reads stock, compares, watches prices, and drafts POs. Rows: `US-PROCUREMENT-REORDER-R001.1` through `.4`.
- **SC-002**: Money gate enforces before submission. Rows: `US-PROCUREMENT-REORDER-R002`.

## Assumptions

- The arbora MCP server is accessible.
- ERPNext inventory and accounting are configured.

## Why a new spec

No spec owns the procurement-reorder skill that checks stock levels and drafts purchase orders.

## Scope and interfaces

In scope: the procurement-reorder skill and its four steps.

Out of scope: the individual items, the arbora act/op calls, and the ERPNext system.
