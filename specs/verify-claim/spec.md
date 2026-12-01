# US-VERIFY-CLAIM — Machine-check a claim via Lean proof and record evidence on the KG

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `RESEARCH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/verify-claim/`
Depends-on: arbora write/ask/act tools, lean-mcp fleet tool, Claim.lean.
Code: `tests/test_verify_claim.py`

## User Scanners & Testing

### User Story 1 - Propose, check, record, and link a formal claim proof (Priority: P1)

A researcher needs to machine-check a formal statement and record the proof receipt as evidence: propose the claim, write a Lean declaration, check it with lean-mcp fleet tool, record the receipt unchanged, link the declaration to the claim, and read the standing.

**Acceptance Scanners**.

1. **Given** a claim to verify, ** When** the researcher loads verify-claim, ** Then** it proposes the claim (write with engine claim operation Propose, response returns claim id), writes the formal statement as a Lean declaration (grep -n "theorem\|lemma" Claim.lean shows named declaration, no sorry), checks it (act fleet.call server lean-mcp tool lean_check, result carries receipt with checker_id/toolchain_version/declaration/artifact_digest/axioms/has_sorry/verdict; refusal like TOOLCHAIN_MISMATCH returns no receipt so report and stop), records the receipt (write engine claim operation RecordEvidence, evidence entry holds same artifact_digest), links the declaration (write formalizes edge from declaration to claim, ask on claim shows formalizes edge), and reads standing (ask engine claim operation Get, standing is proven or unproven with axioms listed).

## User Scanners & Testing

### Failure Recovery

- Propose fails: fix claim id and retry.
- Lean check fails (TOOLCHAIN_MISMATCH/CHECK_TIMEOUT): report and stop.
- RecordEvidence fails: fix evidence format and retry.

## Requirements

- **FR-001**: The workflow invokes six steps. Rows: `US-VERIFY-CLAIM-R001`, `US-VERIFY-CLAIM-R001.1` to `.6`.
- **FR-002**: The workflow enforces Lean declaration has no sorry. Rows: `US-VERIFY-CLAIM-R002`.
- **FR-003**: The workflow records the receipt unchanged. Rows: `US-VERIFY-CLAIM-R003`.

## Success Criteria

- **SC-001**: The workflow proposes, writes, checks, records, links, and reads standing. Rows: `US-VERIFY-CLAIM-R001.1` through `.6`.
- **SC-002**: Lean declaration has no sorry. Rows: `US-VERIFY-CLAIM-R002`.

## Assumptions

- The arbora MCP engine is accessible.
- lean-mcp fleet tool is configured.

## Why a new spec

No spec owns the verify-claim skill that machine-checks claims via Lean proof and records evidence.

## Scope and interfaces

In scope: the verify-claim skill and its six steps.

Out of scope: the individual claims, the Lean declarations, the lean-mcp fleet tool, and the arbora engine.
