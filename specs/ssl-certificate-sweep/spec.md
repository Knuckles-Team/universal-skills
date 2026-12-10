# US-SSL-CERTIFICATE-SWEEP — TLS certificate expiry sweep and report

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `HEALTH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/ssl-certificate-sweep/`
Part: skills.library — Skill library
Depends-on: ssl-expiry-checker, document-converter (atomic skills).
Code: `tests/test_ssl_certificate_sweep.py`

## User Scanners & Testing

### User Story 1 - Check certificate expiry across targets and render sweep report (Priority: P1)

An infra-health-orchestrator needs to connect to supplied targets, parse their TLS certificates for expiration and grade, and render the results as a formatted sweep report. This workflow is read-only and does not rotate or reissue certificates.

**Acceptance Scanners**.

1. **Given** a target host/endpoint list, ** When** the orchestrator loads ssl-certificate-sweep, ** Then** it checks the targets (ssl-expiry-checker, expiry_report has one entry per target with days_remaining and status), and renders the report (document-converter with expiry_report, sweep_document exists and lists every target).

## Edge Cases

- Target unreachable: skip and note.
- Certificate parse fails: retry with different port.
- Document rendering fails: retry with different format.

## Requirements

- **FR-001**: The workflow invokes two steps across two atomic skills in sequential mode. Rows: `US-SSL-CERTIFICATE-SWEEP-R001`, `US-SSL-CERTIFICATE-SWEEP-R001.1` to `.2`.
- **FR-002**: The workflow enforces read-only: no rotation or reissue. Rows: `US-SSL-CERTIFICATE-SWEEP-R002`.
- **FR-003**: The workflow enforces expiry_report covers every target. Rows: `US-SSL-CERTIFICATE-SWEEP-R003`.

## Success Criteria

- **SC-001**: The workflow checks certificates and renders report. Rows: `US-SSL-CERTIFICATE-SWEEP-R001.1` through `.2`.
- **SC-002**: Read-only enforcement: no rotation or reissue. Rows: `US-SSL-CERTIFICATE-SWEEP-R002`.

## Assumptions

- The infra-health-orchestrator agent is available.
- ssl-expiry-checker and document-converter are accessible.

## Why a new spec

No spec owns the ssl-certificate-sweep skill that checks TLS certificate expiry and renders reports.

## Scope and interfaces

In scope: the ssl-certificate-sweep skill and its two steps across two atomic skills.

Out of scope: the individual targets, the ssl-expiry-checker skill, and the document-converter skill.
