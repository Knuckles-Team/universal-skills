---
name: procurement-reorder
description: >-
  Compare stock to reorder points, watch supplier prices, draft purchase orders,
  and stop at the money gate. Use when checking stock levels or drafting a
  purchase order.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '73936ce79582fa7e65c77402dbeccfa9d46c28eb1ca096fd2b6bc8a2725f2967'
  version: '1.9.0'
  domain: business-roles
  skill_type: skill
  tags: [procurement, inventory, purchase-order, reorder]
---

# Procurement and Reorder

Compares stock to reorder points and drafts purchase orders at the money gate.

## Profile inputs

The skill reads from the business profile: `erp_system`, `supplier_threshold`
(percent change above which to flag), `money_gate` (bool).

Read the profile first: call `ask` with `op="eg.storage.KvGet"` and
`params={"namespace": "business.profile", "key": "profile", "shared": true}`.
Stop and ask the owner when a field listed above is absent.

## Composes

`erpnext-inventory`, `erpnext-accounting`

## Gate

Submitting a purchase order waits for the **money** gate. The skill drafts the
order but does not submit without a grant.

Reach the gate through the served approval operations. A gated `act` call
without `execute` opens the approval item. Call `ask` with `op="approvals.get"` for
that item and proceed only when its state is `approved`. A pending or denied item
ends the run at the gate.

<!-- spec:begin -->
## Goal

Compare stock to reorder points, watch supplier prices, draft purchase orders, and stop at the money gate.

## Steps

1. Read stock levels from the ERP inventory. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"items": [...]}}`.
   - Run: `act`
   - Verify: Verify that the response returns current stock for each tracked item.
2. Compare stock to reorder points. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"stock_levels": [...], "reorder_points": [...]}}`.
   - Run: `act`
   - Verify: Verify that each item's stock level is checked against its reorder point. Flag items where current stock is at or below the reorder point.
3. Watch supplier prices. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"item_id": "<id>", "supplier": "<name>"}}`. Flag items where the price change exceeds the profile threshold.
   - Run: `act`
   - Verify: Verify that the flagging decision is consistent.
4. Draft the purchase order. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"items": [...], "supplier": "<supplier>"}}`. Select the supplier based on the profile's preferred supplier list.
   - Run: `act`
   - Verify: Verify that the draft includes item name, quantity, price and total.

## Outputs

- Verify that the draft includes item name, quantity, price and total.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that the response returns current stock for each tracked item | Report and stop with `waiting` state. |
| Step 2 fails | The check did not hold: Verify that each item's stock level is checked against its reorder point. Flag items where current stock is at or below the reorder point | Stop, read the output of `act`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: Verify that the flagging decision is consistent | Use the last known price and flag for review. |
| Step 4 fails | The check did not hold: Verify that the draft includes item name, quantity, price and total | Use the last known price and flag for review. |
<!-- spec:end -->

Each step reaches its system through a connector: call `find` with the step's intent to
name the connector and tool, then pass them to `fleet.call`.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Stock data not available | Inventory system offline | Report and stop with `waiting` state. |
| Supplier price unavailable | No price on file | Use the last known price and flag for review. |
| Money gate denied | Purchase blocked | Queue the draft for manual approval and report `blocked`. |

## Run record

End every run with one record with three fields: `done` (the items finished),
`exceptions` (the items that need a person) and `next_gate` (the gate the run
waits at, or `none`).
