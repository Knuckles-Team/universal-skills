# US-SECURITY-SCAN — Run automated security scanning across codebases

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SECURITY-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/security-scan/`
Part: skills.library — Skill library
Depends-on: Bandit, cargo-deny, semgrep, safety, Ruff, custom rules.
Code: `tests/test_security_scan.py`

## User Scanners & Testing

### User Story 1 - Run automated security scanning across Python and Rust codebases (Priority: P1)

A security engineer needs to run automated security scanning across codebases: Bandit for Python, cargo-deny for Rust, semgrep for cross-language SAST, safety for dependency CVEs, and custom rules for the Knuckles-Team architecture. Generates a structured report with severity-ranked findings.

**Acceptance Scanners**.

1. **Given** a target repository, ** When** the engineer loads security-scan, ** Then** it installs scanning tools (pip install bandit safety ruff semgrep), runs Python scanning (Bandit for Python code, semgrep for cross-language SAST, safety for dependency CVEs, Ruff for linting), runs Rust scanning (cargo-deny for Rust deps, cargo-audit for Rust crates), and generates a structured report with severity-ranked findings.

## User Scanners & Testing

### Requirements

- Python repos: Bandit, semgrep, safety, Ruff.
- Rust repos: cargo-deny, cargo-audit.
- Structured report with severity-ranked findings.

### Edge Cases

- Scanning tool not installed: install and retry.
- Scan fails on specific file: skip and note.
- Report generation fails: retry with different output format.

## Requirements

- **FR-001**: The workflow supports both Python and Rust scanning. Rows: `US-SECURITY-SCAN-R001`, `US-SECURITY-SCAN-R001.1` to `.2`.
- **FR-002**: The workflow enforces severity-ranked findings in the report. Rows: `US-SECURITY-SCAN-R002`.
- **FR-003**: The workflow supports custom Knuckles-Team rules. Rows: `US-SECURITY-SCAN-R003`.

## Success Criteria

- **SC-001**: The workflow scans Python and Rust codebases. Rows: `US-SECURITY-SCAN-R001.1` through `.2`.
- **SC-002**: Severity-ranked findings are in the report. Rows: `US-SECURITY-SCAN-R002`.

## Assumptions

- Scanning tools (Bandit, cargo-deny, semgrep, safety, Ruff) are installable.

## Why a new spec

No spec owns the security-scan skill that runs automated security scanning across codebases.

## Scope and interfaces

In scope: the security-scan skill and its Python/Rust scanning steps.

Out of scope: the individual codebases, the scanning tools, and the security report.
