---
name: production-batch-record
description: >-
  Record one batch with inputs, lot numbers, quantities, steps and operator;
  link finished lots to input lots; and answer trace queries in both directions.
  Use when recording a production batch or tracing a lot.
license: MIT
metadata:
  spec_digest: '3fb5d5603f458097f01912e913cfc8b0fa9b82c88f597a1d07db231eb797d771'
  version: '1.7.0'
  domain: business-roles
  skill_type: skill
  tags: [production, batch, traceability, lot]
---

# Production Batch Record and Lot Traceability

Records production batches and provides bidirectional lot traceability.

## Profile inputs

The skill reads from the business profile: `erp_system`, `lot_prefix`,
`production_gate` (bool — whether releasing a lot needs the production gate).

## Composes

`erpnext-inventory`, `paperless-ngx-document-management`

## Gate

Releasing a lot for sale waits for the **production quality** gate. The skill
records the batch but does not release without a grant.

## Steps

1. Record the batch. Call `act` with `op="inventory.create_batch"`
   and `params={"lot_id": "<id>", "inputs": [...], "steps": [...],
   "operator": "<name>"}`. Verify that the response returns the batch id and
   all inputs are recorded.
2. Link finished lots to input lots. Call `act` with
   `op="inventory.link_lots"` and `params={"input_lots": [...], "output_lot":
   "<lot_id>", "batch_id": "<id>", "quantities": [...]}`. Verify that the
   linkage is stored.
3. Answer a trace query in both directions. Call `act` with
   `op="inventory.trace_forward"` and `params={"lot_id": "<lot>"}` for forward
   trace. Then call `act` with `op="inventory.trace_backward"` and
   `params={"lot_id": "<lot>"}` for backward trace. Verify that each direction
   returns a linked lot list.
4. Stop before releasing. Call `act` with `op="inventory.check_release_status"`
   and `params={"lot_id": "<lot>"}`. Do not release any lot for sale without
   the production quality gate grant. Verify that no release action was taken.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Lot not found | Invalid lot id | Report and stop with `waiting` state. |
| Batch linkage missing | Lot created without batch record | Report the orphan lot and stop. |
| Production gate denied | Quality gate rejected | Report the lot as unreleased and end with `blocked`. |

<!-- spec:begin -->
## Goal

Record production batches and provide bidirectional lot traceability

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
