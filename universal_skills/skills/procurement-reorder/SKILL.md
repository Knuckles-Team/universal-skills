---
name: procurement-reorder
description: >-
  Compare stock to reorder points, watch supplier prices, draft purchase orders,
  and stop at the money gate. Use when checking stock levels or drafting a
  purchase order.
license: MIT
metadata:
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
