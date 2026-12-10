# US-PRODUCTION-BATCH-RECORD — Record production batches and provide bidirectional lot traceability

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `BUSINESS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/production-batch-record/`
Part: skills.library — Skill library
Depends-on: arbora act/op, erpnext-inventory, paperless-ngx-document-management.
Code: `tests/test_production_batch_record.py`

## User Scanners & Testing

### User Story 1 - Record batches and trace lots bidirectionally (Priority: P1)

An operator needs to record production batches with inputs, lot numbers, quantities, steps, and operators; link finished lots to input lots; and answer trace queries in both directions (input → output, output → input). Uses the production quality gate — releasing a lot needs a grant.

**Acceptance Scanners**.

1. **Given** a production batch to record, ** When** the operator loads production-batch-record, ** Then** it records the batch (act op=inventory.create_batch, returns batch id and all inputs), links finished lots to input lots (act op=inventory.link_lots, returns link confirmation), and answers trace queries (act op=inventory.trace, returns bidirectional lot path).

## Edge Cases

- Batch creation fails: fix lot_id and retry.
- Lot linking fails: check input/output lot IDs and retry.
- Trace query fails: retry with different lot ID.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-PRODUCTION-BATCH-RECORD-R001`, `US-PRODUCTION-BATCH-RECORD-R001.1` to `.3`.
- **FR-002**: The workflow enforces the production quality gate before releasing. Rows: `US-PRODUCTION-BATCH-RECORD-R002`.
- **FR-003**: The workflow supports bidirectional lot tracing. Rows: `US-PRODUCTION-BATCH-RECORD-R003`.

## Success Criteria

- **SC-001**: The workflow records batches, links lots, and traces bidirectionally. Rows: `US-PRODUCTION-BATCH-RECORD-R001.1` through `.3`.
- **SC-002**: Production quality gate enforces before releasing. Rows: `US-PRODUCTION-BATCH-RECORD-R002`.

## Assumptions

- The arbora MCP server is accessible.
- ERPNext inventory and paperless-ngx are configured.

## Why a new spec

No spec owns the production-batch-record skill that records production batches and provides bidirectional lot traceability.

## Scope and interfaces

In scope: the production-batch-record skill and its three steps.

Out of scope: the individual batches, the arbora act/op calls, and the ERPNext system.
