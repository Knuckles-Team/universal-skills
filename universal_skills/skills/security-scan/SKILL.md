---
name: security-scan
description: >-
  Run automated security scanning across codebases — Bandit for Python,
  cargo-deny for Rust, semgrep for cross-language SAST, safety for
  dependency CVEs, and custom rules for the Knuckles-Team architecture.
  Generates a structured report with severity-ranked findings.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '6dc611a5e0a94bafa9ad28af9591a82472194a380e940b96aff4d1d5d2fa7335'
  version: '1.9.0'
  author: Knuckles-Team
  domain: security-tools
  skill_type: skill
  tags: [security, scanning, bandit, semgrep, cargo-deny, safety, sast]
---

# Security Scan

## Overview

Runs automated security scanning across a target repository and produces
a structured report. Supports Python repos (Bandit, semgrep, safety, Ruff)
and Rust repos (cargo-deny, cargo-audit).

## Prerequisites

Install scanning tools before running:

```bash
pip install bandit safety ruff semgrep
cargo install cargo-deny cargo-audit
```

If a tool is missing the skill skips that stage gracefully.

<!-- spec:begin -->
## Goal

Run automated security scanning across codebases — Bandit for Python, cargo-deny for Rust, semgrep for cross-language SAST, safety for dependency CVEs, and custom rules for the Knuckles-Team architecture.

## Steps

1. Verify the target is a git repository and identify its primary language.
   - Run: `pyproject.toml`
   - Verify: For `pyproject.toml` (Python), `Cargo.toml` (Rust), or `package.json` (JS/TS). Ask the caller to specify the path if it cannot be determined.
2. **Stage 1: Bandit** — For Python repos, run `bandit -r -lll <repo>/` to find HIGH/CRITICAL severity issues.
   - Run: `bandit -r -lll <repo>/`
   - Verify: The output lists severity, filename, and line number. Save to `<repo>/security-bandit.txt`.
3. **Stage 2: Safety** — For Python repos, extract packages and run `safety check -i` against known CVE databases.
   - Run: `safety check -i`
   - Verify: The output lists CVE IDs and affected package versions. Save to `<repo>/safety-report.json`.
4. **Stage 3: Semgrep** — Run `semgrep --config=auto --json <repo>/` for cross-language SAST.
   - Run: `semgrep --config=auto --json <repo>/`
   - Verify: The JSON output lists `extra.message`, `extra.severity`, and `path` for each result. Save to `<repo>/semgrep-report.json`.
5. **Stage 4: Ruff Security** — Run `ruff check --select=E,W,F,BLE,SQL,SSRF,PTH,H,S <repo>/` for security-oriented lint rules.
   - Run: `ruff check --select=E,W,F,BLE,SQL,SSRF,PTH,H,S <repo>/`
   - Verify: Each finding has a code prefix (S101, S301, etc.) and file location. Save to `<repo>/ruff-security.txt`.
6. **Stage 5: cargo-deny** — For Rust repos, run `cargo deny check` to catch vulnerable dependencies and license issues.
   - Run: `cargo deny check`
   - Verify: Each finding has a `CARGO_AUDIT_*` or `CARGO_DENY_*` code. Save to `<repo>/cargo-deny-report.txt`.
7. **Stage 6: cargo-audit** — For Rust repos with `Cargo.lock`, run `cargo audit`.
   - Run: `Cargo.lock`
   - Verify: Each advisory has a `name`, `version`, and `advisory.id`. Save to `<repo>/cargo-audit-report.txt`.
8. **Stage 7: Secret scanning** — Grep for `api_key`, `password`, `secret`, `token`, `private_key` across source files (excluding tests, fixtures, generated files).
   - Run: `api_key`
   - Verify: Each match includes a file path and line number. Save to `<repo>/secret-scan.txt`.
9. **Stage 8: Dangerous code scan** — Grep for `eval(`, `exec(`, `os.system(`, `os.popen(`, `pickle.load(` across source files.
   - Run: `eval(`
   - Verify: Each match includes the function name and file location. Save to `<repo>/dangerous-code.txt`.
10. **Stage 9: Compile report** — Aggregate all findings into `<repo>/SECURITY_SCAN_REPORT.md` with executive summary, severity-ranked findings with file:line references, and remediation recommendations.
   - Run: `<repo>/SECURITY_SCAN_REPORT.md`
   - Verify: The report lists at least one section per tool and counts by severity.

## Outputs

- The report lists at least one section per tool and counts by severity.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: For `pyproject.toml` (Python), `Cargo.toml` (Rust), or `package.json` (JS/TS). Ask the caller to specify the path if it cannot be determined | Stop, read the output of `pyproject.toml`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: The output lists severity, filename, and line number. Save to `<repo>/security-bandit.txt` | Isolate the file, report it separately, continue scanning the rest |
| Step 3 fails | The check did not hold: The output lists CVE IDs and affected package versions. Save to `<repo>/safety-report.json` | Run `uv pip freeze > requirements.txt` first, or pass a `requirements.txt` path |
| Step 4 fails | The check did not hold: The JSON output lists `extra.message`, `extra.severity`, and `path` for each result. Save to `<repo>/semgrep-report.json` | Run with `--timeout 60 --max-target-bytes 1048576`, or restrict to `--include=*.py,*.js,*.ts,*.rs` |
| Step 5 fails | The check did not hold: Each finding has a code prefix (S101, S301, etc.) and file location. Save to `<repo>/ruff-security.txt` | Run with `--timeout 60 --max-target-bytes 1048576`, or restrict to `--include=*.py,*.js,*.ts,*.rs` |
| Step 6 fails | The check did not hold: Each finding has a `CARGO_AUDIT_*` or `CARGO_DENY_*` code. Save to `<repo>/cargo-deny-report.txt` | Run `cargo build --workspace` first, or skip cargo-deny |
| Step 7 fails | The check did not hold: Each advisory has a `name`, `version`, and `advisory.id`. Save to `<repo>/cargo-audit-report.txt` | Run `cargo build --workspace` first, or skip cargo-deny |
| Step 8 fails | The check did not hold: Each match includes a file path and line number. Save to `<repo>/secret-scan.txt` | Verify the target path is a valid git repository with source files |
| Step 9 fails | The check did not hold: Each match includes the function name and file location. Save to `<repo>/dangerous-code.txt` | Verify the target path is a valid git repository with source files |
| Step 10 fails | The check did not hold: The report lists at least one section per tool and counts by severity | Verify the target path is a valid git repository with source files |
<!-- spec:end -->

## Knuckles-Team Focus Areas

When the target is one of the core repos:

- **Meristem**: Docker shell injection, sandbox escape, network egress
- **Arbora**: Auth bypass, CSRF, JWT validation, LDAP security
- **Scion SDK**: OIDC discovery SSRF, egress validation, TLS
- **Medulla**: auth_mode bypass, wire protocol auth, embedded isolation

## Output

The scan produces the following artifacts in the target repository:

| File | Content |
|------|---------|
| `SECURITY_SCAN_REPORT.md` | Consolidated report with all findings |
| `security-bandit.txt` | Bandit scan results (Python only) |
| `safety-report.json` | Dependency CVE scan results (Python only) |
| `semgrep-report.json` | Cross-language SAST results (JSON) |
| `ruff-security.txt` | Ruff security lint results (Python only) |
| `cargo-deny-report.txt` | Cargo dependency/license check (Rust only) |
| `cargo-audit-report.txt` | Rust crate CVE scan (Rust only) |
| `secret-scan.txt` | Hardcoded secret pattern scan results |
| `dangerous-code.txt` | Dangerous function usage scan results |

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `bandit` crashes on syntax error | File has invalid Python syntax | Isolate the file, report it separately, continue scanning the rest |
| `safety` returns no results | No lockfile or no installed packages | Run `uv pip freeze > requirements.txt` first, or pass a `requirements.txt` path |
| `semgrep` hangs | Large repo with deep file trees | Run with `--timeout 60 --max-target-bytes 1048576`, or restrict to `--include=*.py,*.js,*.ts,*.rs` |
| `cargo deny` fails on missing Cargo.lock | Repo has not been built yet | Run `cargo build --workspace` first, or skip cargo-deny |
| `cargo audit` needs fingerprint generation | First run requires initial fingerprint | Run `cargo audit fingerprint` first, then retry `cargo audit` |
| Secret scan returns false positives | Pattern matched a variable name or regex | Filter output manually or add exclusion comments in source |
| Report is empty | No files found in any scan stage | Verify the target path is a valid git repository with source files |
