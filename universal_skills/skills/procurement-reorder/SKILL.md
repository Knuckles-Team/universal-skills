---
name: procurement-reorder
description: >-
  Compare stock to reorder points, watch supplier prices, draft purchase orders,
  and stop at the money gate. Use when checking stock levels or drafting a
  purchase order.
license: MIT
metadata:
  spec_digest: 'ab9802d257b0041f354f2848c64c179ba3a6d9a908222a3cde1e2c45d14df5b9'
  version: '1.7.0'
  domain: business-roles
  skill_type: skill
  tags: [procurement, inventory, purchase-order, reorder]
---

# Procurement and Reorder

Compares stock to reorder points and drafts purchase orders at the money gate.

## Profile inputs

The skill reads from the business profile: `erp_system`, `supplier_threshold`
(percent change above which to flag), `money_gate` (bool).

## Composes

`erpnext-inventory`, `erpnext-accounting`

## Gate

Submitting a purchase order waits for the **money** gate. The skill drafts the
order but does not submit without a grant.

## Steps

1. Read stock levels from the ERP inventory. Call `act` with
   `op="inventory.read_stock"` and `params={"items": [...]}`. Verify that the
   response returns current stock for each tracked item.
2. Compare stock to reorder points. Call `act` with
   `op="inventory.compare_reorder"` and `params={"stock_levels": [...],
   "reorder_points": [...]}`. Verify that each item's stock level is
   checked against its reorder point. Flag items where current stock is at or
   below the reorder point.
3. Watch supplier prices. Call `act` with `op="erp.read_supplier_price"`
   and `params={"item_id": "<id>", "supplier": "<name>"}`. Flag items where the price change
   exceeds the profile threshold. Verify that the flagging decision is consistent.
4. Draft the purchase order. Call `act` with
   `op="erp.create_purchase_order"` and `params={"items": [...], "supplier":
   "<supplier>"}`. Select the supplier based on the profile's preferred supplier list.
   Verify that the draft includes item name, quantity, price and total.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Stock data not available | Inventory system offline | Report and stop with `waiting` state. |
| Supplier price unavailable | No price on file | Use the last known price and flag for review. |
| Money gate denied | Purchase blocked | Queue the draft for manual approval and report `blocked`. |

<!-- spec:begin -->
## Goal

Compare stock to reorder points and draft purchase orders

## Steps

1. Initialize mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.setup`
   - Verify: All inputs available
2. Execute mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.execute`
   - Verify: Output produced
3. Verify mcp-endpoint-oidc-tls-hardening results
   - Run: `mcp-endpoint-oidc-tls-hardening.verify`
   - Verify: Success criteria met
4. Complete step 1 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 1 completes successfully
5. Complete step 2 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
<!-- spec:end -->
