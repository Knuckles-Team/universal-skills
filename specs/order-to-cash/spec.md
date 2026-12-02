# US-ORDER-TO-CASH — order-to-cash

Owner: universal-skills.

## Delivery mapping

Component: `universal_skills/skills/order-to-cash/`
Code: `tests/test_order-to-cash.py`

## User Scanners & Testing

### User Story 1 - order-to-cash (Priority: P1)

Follow a paid order from the payment processor to the ERP sales order and
  payment entry, queue fulfillment, notify the customer, and reconcile against
  payment. Use when processing a new order or r

## Edge Cases

- Tool unavailable: check tool availability and retry.
- Execution fails: detect error and retry with correct command.

## Requirements

- **FR-001**: The skill executes its primary capability. Rows: `US-ORDER-TO-CASH-R001`, `US-ORDER-TO-CASH-R001.1` to `.31`.
- **FR-002**: The skill produces valid output with error handling. Rows: `US-ORDER-TO-CASH-R002`.
- **FR-003**: The skill handles failures gracefully. Rows: `US-ORDER-TO-CASH-R003`.

## Success Criteria

- **SC-001**: The skill performs its primary capability correctly. Rows: `US-ORDER-TO-CASH-R001.1` through `.31`.
- **SC-002**: Error handling works as documented. Rows: `US-ORDER-TO-CASH-R002`.

## Assumptions

- Required tools and dependencies are accessible.

## Why a new spec

No spec owned the order-to-cash skill.

## Scope and interfaces

In scope: the order-to-cash skill and its 5 execution steps.

Out of scope: the individual tools called by the skill.
