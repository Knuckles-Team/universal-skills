---
name: order-to-cash
description: >-
  Follow a paid order from the payment processor to the ERP sales order and
  payment entry, queue fulfillment, notify the customer, and reconcile against
  payment. Use when processing a new order or reconciling order to cash.
license: MIT
metadata:
  spec_digest: '3d8ba195cc0544df6bb4d7d71b38b938877427e5ef201e0e6b5fc8979d6e8e0c'
  version: '1.7.0'
  domain: business-roles
  skill_type: skill
  tags: [finance, order-to-cash, erp, reconciliation]
---

# Order to Cash

Follows a paid order from receipt through fulfillment to reconciliation.

## Profile inputs

The skill reads from the business profile: `payment_processor`, `erp_system`,
`fulfillment_system`, `outbound_mail` (bool — whether mail needs publish gate).

## Composes

`erpnext-accounting`, `erpnext-inventory`,
`listmonk-transactional-messaging`

## Gate

The customer notification step waits for the **publish** gate when the profile
marks `outbound_mail` as gated. Submitting a sales order for a new customer
waits for the **money** gate.

## Steps

1. Receive the paid order from the payment processor. Call `act` with
   `op="processor.read"` and `params={"order_id": "<id>"}`. Verify that the
   response confirms payment status and the order is paid.
2. Create the sales order and payment entry in the ERP. Call `act` with
   `op="erp.create_sales_order"` and `params={"order_id": "<id>",
   "customer_id": "<cid>", "items": [...]}`. Verify that the ERP returns a
   sales order number and the payment entry is recorded.
3. Queue fulfillment by writing to the inventory system. Call `act` with
   `op="inventory.reserve"` and `params={"sales_order_id": "<number>",
   "stock_items": [...]}`. Verify that the reservation is confirmed with
   quantities.
4. Notify the customer. Compose the notification from the profile template.
   Call `act` with `op="messaging.send"` and `params={"template": "order",
   "recipient": "<email>"}`. If the profile marks outbound mail as gated,
   request the publish gate and wait for a grant before sending.
   Verify that the message was sent or is queued for delivery.
5. Reconcile the order against its payment. Call `act` with
   `op="erp.reconcile"` and `params={"sales_order_id": "<number>"}`. Verify
   that the ERP payment entry matches the processor receipt by amount and
   currency. Report a mismatch as an exception.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Payment status not confirmed | Processor returned pending or failed | Stop the order and alert the finance team. |
| ERP write fails with duplicate | Order already processed | Read the existing sales order and proceed to reconciliation. |
| Inventory reservation fails | Stock unavailable | Flag the order as low-stock and notify the customer. |
| Publish gate denied | Gate request rejected | Log the denial and report the order as pending notification. |
| Reconciliation mismatch | Amount or currency differs | Queue the exception for manual review; do not auto-correct. |

<!-- spec:begin -->
## Goal

Order to Cash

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
