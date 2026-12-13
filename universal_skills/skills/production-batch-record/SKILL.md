---
name: production-batch-record
description: >-
  Record one batch with inputs, lot numbers, quantities, steps and operator;
  link finished lots to input lots; and answer trace queries in both directions.
  Use when recording a production batch or tracing a lot.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '15e72fa650d6df2e8469b7735e2c6aeceb2864724aab80c443c04a006fdc973b'
  version: '1.9.0'
  domain: business-roles
  skill_type: skill
  tags: [production, batch, traceability, lot]
---

# Production Batch Record and Lot Traceability

Records production batches and provides bidirectional lot traceability.

## Profile inputs

The skill reads from the business profile: `erp_system`, `lot_prefix`,
`production_gate` (bool — whether releasing a lot needs the production gate).

Read the profile first: call `ask` with `op="eg.storage.KvGet"` and
`params={"namespace": "business.profile", "key": "profile", "shared": true}`.
Stop and ask the owner when a field listed above is absent.

## Composes

`erpnext-inventory`, `paperless-ngx-document-management`

## Gate

Releasing a lot for sale waits for the **production quality** gate. The skill
records the batch but does not release without a grant.

Reach the gate through the served approval operations. A gated `act` call
without `execute` opens the approval item. Call `ask` with `op="approvals.get"` for
that item and proceed only when its state is `approved`. A pending or denied item
ends the run at the gate.

<!-- spec:begin -->
## Goal

Record one batch with inputs, lot numbers, quantities, steps and operator; link finished lots to input lots; and answer trace queries in both directions.

## Steps

1. Record the batch. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"lot_id": "<id>", "inputs": [...], "steps": [...], "operator": "<name>"}}`.
   - Run: `act`
   - Verify: Verify that the response returns the batch id and all inputs are recorded.
2. Link finished lots to input lots. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"input_lots": [...], "output_lot": "<lot_id>", "batch_id": "<id>", "quantities": [...]}}`.
   - Run: `act`
   - Verify: Verify that the linkage is stored.
3. Answer a trace query in both directions. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"lot_id": "<lot>"}}` for forward trace. Next, call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"lot_id": "<lot>"}}` for backward trace.
   - Run: `act`
   - Verify: Verify that each direction returns a linked lot list.
4. Stop before releasing. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"lot_id": "<lot>"}}`. Do not release any lot for sale without the production quality gate grant.
   - Run: `act`
   - Verify: Verify that no release action was taken.

## Outputs

- Verify that no release action was taken.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that the response returns the batch id and all inputs are recorded | Report the orphan lot and stop. |
| Step 2 fails | The check did not hold: Verify that the linkage is stored | Report the orphan lot and stop. |
| Step 3 fails | The check did not hold: Verify that each direction returns a linked lot list | Stop, read the output of `act`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: Verify that no release action was taken | Report the lot as unreleased and end with `blocked`. |
<!-- spec:end -->

Each step reaches its system through a connector: call `find` with the step's intent to
name the connector and tool, then pass them to `fleet.call`.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Lot not found | Invalid lot id | Report and stop with `waiting` state. |
| Batch linkage missing | Lot created without batch record | Report the orphan lot and stop. |
| Production gate denied | Quality gate rejected | Report the lot as unreleased and end with `blocked`. |

## Run record

End every run with one record with three fields: `done` (the items finished),
`exceptions` (the items that need a person) and `next_gate` (the gate the run
waits at, or `none`).
