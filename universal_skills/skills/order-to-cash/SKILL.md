---
name: order-to-cash
description: >-
  Follow a paid order from the payment processor to the ERP sales order and
  payment entry, queue fulfillment, notify the customer, and reconcile against
  payment. Use when processing a new order or reconciling order to cash.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '4f055a9b085ad6a41ffa30a60b6f26ea15fbe468352543e7f635cdb3a5e47b68'
  version: '1.9.0'
  domain: business-roles
  skill_type: skill
  tags: [finance, order-to-cash, erp, reconciliation]
---

# Order to Cash

Follows a paid order from receipt through fulfillment to reconciliation.

## Profile inputs

The skill reads from the business profile: `payment_processor`, `erp_system`,
`fulfillment_system`, `outbound_mail` (bool — whether mail needs publish gate).

Read the profile first: call `ask` with `op="eg.storage.KvGet"` and
`params={"namespace": "business.profile", "key": "profile", "shared": true}`.
Stop and ask the owner when a field listed above is absent.

## Composes

`erpnext-accounting`, `erpnext-inventory`,
`listmonk-transactional-messaging`

## Gate

The customer notification step waits for the **publish** gate when the profile
marks `outbound_mail` as gated. Submitting a sales order for a new customer
waits for the **money** gate.

Reach the gate through the served approval operations. A gated `act` call
without `execute` opens the approval item. Call `ask` with `op="approvals.get"` for
that item and proceed only when its state is `approved`. A pending or denied item
ends the run at the gate.

<!-- spec:begin -->
## Goal

Follow a paid order from the payment processor to the ERP sales order and payment entry, queue fulfillment, notify the customer, and reconcile against payment.

## Steps

1. Receive the paid order from the payment processor. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"order_id": "<id>"}}`.
   - Run: `act`
   - Verify: Verify that the response confirms payment status and the order is paid.
2. Create the sales order and payment entry in the ERP. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"order_id": "<id>", "customer_id": "<cid>", "items": [...]}}`.
   - Run: `act`
   - Verify: Verify that the ERP returns a sales order number and the payment entry is recorded.
3. Queue fulfillment by writing to the inventory system. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"sales_order_id": "<number>", "stock_items": [...]}}`.
   - Run: `act`
   - Verify: Verify that the reservation is confirmed with quantities.
4. Notify the customer. Compose the notification from the profile template. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"template": "order", "recipient": "<email>"}}`. If the profile marks outbound mail as gated, request the publish gate and wait for a grant before sending.
   - Run: `act`
   - Verify: Verify that the message was sent or is queued for delivery.
5. Reconcile the order against its payment. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"sales_order_id": "<number>"}}`.
   - Run: `act`
   - Verify: Verify that the ERP payment entry matches the processor receipt by amount and currency. Report a mismatch as an exception.

## Outputs

- Verify that the ERP payment entry matches the processor receipt by amount and currency. Report a mismatch as an exception.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that the response confirms payment status and the order is paid | Stop the order and alert the finance team. |
| Step 2 fails | The check did not hold: Verify that the ERP returns a sales order number and the payment entry is recorded | Read the existing sales order and proceed to reconciliation. |
| Step 3 fails | The check did not hold: Verify that the reservation is confirmed with quantities | Flag the order as low-stock and notify the customer. |
| Step 4 fails | The check did not hold: Verify that the message was sent or is queued for delivery | Log the denial and report the order as pending notification. |
| Step 5 fails | The check did not hold: Verify that the ERP payment entry matches the processor receipt by amount and currency. Report a mismatch as an exception | Queue the exception for manual review; do not auto-correct. |
<!-- spec:end -->

Each step reaches its system through a connector: call `find` with the step's intent to
name the connector and tool, then pass them to `fleet.call`.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Payment status not confirmed | Processor returned pending or failed | Stop the order and alert the finance team. |
| ERP write fails with duplicate | Order already processed | Read the existing sales order and proceed to reconciliation. |
| Inventory reservation fails | Stock unavailable | Flag the order as low-stock and notify the customer. |
| Publish gate denied | Gate request rejected | Log the denial and report the order as pending notification. |
| Reconciliation mismatch | Amount or currency differs | Queue the exception for manual review; do not auto-correct. |

## Run record

End every run with one record with three fields: `done` (the items finished),
`exceptions` (the items that need a person) and `next_gate` (the gate the run
waits at, or `none`).
