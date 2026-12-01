#!/usr/bin/env python3
"""Automated security scanner for codebases.

Runs Bandit, Semgrep, Safety, Ruff security, cargo-deny, cargo-audit,
and custom secret/dangerous-code scans. Produces a consolidated report.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def run(cmd, cwd=None, timeout=120):
    """Run a command and return (exit_code, stdout, stderr)."""
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd
        )
        return result.returncode, result.stdout, result.stderr
    except FileNotFoundError:
        return -1, "", f"Command not found: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return -2, "", f"Timeout after {timeout}s"


def detect_language(repo_path):
    """Detect the primary languages of the repository."""
    langs = []
    if (repo_path / "pyproject.toml").is_file():
        langs.append("python")
    if (repo_path / "Cargo.toml").is_file():
        langs.append("rust")
    return langs


def run_bandit(repo_path):
    """Run Bandit security scanner on Python code."""
    return run(["bandit", "-r", "-lll", str(repo_path)], cwd=repo_path)


def run_safety(repo_path):
    """Run Safety dependency CVE check."""
    results = run(["safety", "check", "-i"], cwd=repo_path)
    if (repo_path / "requirements.txt").is_file():
        results = run(
            ["safety", "check", "--requirements",
             str(repo_path / "requirements.txt"), "-i"],
            cwd=repo_path,
        )
    return results


def run_semgrep(repo_path):
    """Run Semgrep cross-language SAST."""
    return run(
        [
            "semgrep", "--config=auto", "--json", "--timeout=60",
            "--max-target-bytes=1048576", "--exclude=test",
            "--exclude=tests", "--exclude=fixture", "--exclude=spec",
            "--exclude=__pycache__", str(repo_path),
        ],
        cwd=repo_path,
    )


def run_ruff_security(repo_path):
    """Run Ruff security-oriented lint rules."""
    return run(
        [
            "ruff", "check",
            "--select=E,W,F,BLE,SQL,SSRF,PTH,H,S,SIM,C9",
            "--output-format=concise", str(repo_path),
        ],
        cwd=repo_path,
    )


def run_cargo_deny(repo_path):
    """Run cargo-deny on Rust code."""
    return run(["cargo", "deny", "check"], cwd=repo_path)


def run_cargo_audit(repo_path):
    """Run cargo-audit on Rust code."""
    if not (repo_path / ".cargo/audit-fingerprint.json").is_file():
        run(["cargo", "audit", "fingerprint"], cwd=repo_path)
    return run(["cargo", "audit"], cwd=repo_path)


SECRET_PATTERNS = [
    r"(?i)api[_-]?key\s*[=:]\s*['\"]?(\w{16,})",
    r"(?i)secret[_-]?key\s*[=:]\s*['\"]?(\w{16,})",
    r"(?i)password\s*[=:]\s*['\"]?(\w{4,})",
    r"(?i)token\s*[=:]\s*['\"]?(\w{16,})",
    r"(?i)private[_-]?key\s*[=:]\s*['\"]?(-----BEGIN|[\w+/=]{20,})",
    r"(?i)credential\s*[=:]\s*['\"]?(\w{8,})",
    r"(?i)access[_-]?key\s*[=:]\s*['\"]?(\w{16,})",
    r"(?i)client[_-]?secret\s*[=:]\s*['\"]?(\w{8,})",
    r"(?i)auth[_-]?token\s*[=:]\s*['\"]?(\w{16,})",
    r"(?i)connection[_-]?string\s*[=:]\s*['\"]?(.+?)['\"]?",
    r"(?i)database[_-]?url\s*[=:]\s*['\"]?(.+?)['\"]?",
    r"(?i)bearer\s+\S+",
]

DANGEROUS_PATTERNS = [
    (r"\beval\s*\(", "eval()"),
    (r"\bexec\s*\(", "exec()"),
    (r"\bos\.system\s*\(", "os.system()"),
    (r"\bos\.popen\s*\(", "os.popen()"),
    (r"\bpickle\.load\s*\(", "pickle.load()"),
    (r"\bsubprocess\.run.*shell\s*=\s*True", "subprocess shell=True"),
]


def scan_secrets(repo_path):
    """Grep for hardcoded secret patterns in source files."""
    exclude_dirs = {"test", "tests", "fixture", "fixtures",
                    "__pycache__", ".git"}
    found = []
    for fpath in sorted(repo_path.rglob("*")):
        if fpath.is_dir():
            if fpath.name in exclude_dirs:
                continue
            continue
        if fpath.name.endswith((".pyc", ".pyo")):
            continue
        try:
            content = fpath.read_text(errors="ignore")
        except (OSError, UnicodeDecodeError):
            continue
        for i, line in enumerate(content.split("\n"), 1):
            for pattern in SECRET_PATTERNS:
                if re.search(pattern, line):
                    stripped = line.strip()
                    if any(stripped.startswith((
                        "r'", 'r"', "#", "//", "*", "def ", "return",
                        "raise", "except", "import", "class "
                    ))):
                        continue
                    rel = fpath.relative_to(repo_path)
                    found.append(f"{rel}:{i}: {stripped[:200]}")
                    break
    out_path = repo_path / "secret-scan.txt"
    with open(out_path, "w") as f:
        f.write(f"Secrets found: {len(found)}\n")
        if found:
            f.write("\n".join(found))
        else:
            f.write("No hardcoded secrets found.\n")
    return len(found), found


def scan_dangerous_code(repo_path):
    """Grep for dangerous function usage."""
    exclude_dirs = {"test", "tests", "fixture", "fixtures",
                    "__pycache__", ".git"}
    found = []
    for fpath in sorted(repo_path.rglob("*")):
        if fpath.is_dir():
            if fpath.name in exclude_dirs:
                continue
            continue
        if fpath.suffix not in (".py", ".js", ".ts", ".rs", ".sh"):
            continue
        try:
            content = fpath.read_text(errors="ignore")
        except (OSError, UnicodeDecodeError):
            continue
        for pattern, name in DANGEROUS_PATTERNS:
            for i, line in enumerate(content.split("\n"), 1):
                if re.search(pattern, line):
                    rel = fpath.relative_to(repo_path)
                    if "noqa" in line or "nosec" in line:
                        continue
                    found.append(
                        f"{rel}:{i}: {name} - {line.strip()[:200]}"
                    )
    out_path = repo_path / "dangerous-code.txt"
    with open(out_path, "w") as f:
        f.write(f"Dangerous patterns found: {len(found)}\n")
        if found:
            f.write("\n".join(found))
        else:
            f.write("No dangerous code patterns found.\n")
    return len(found), found


def generate_report(
    repo_path, languages, bandit, safety, semgrep, ruff,
    cargo_deny, cargo_audit, secrets, dangerous,
    secrets_detail=None, dangerous_detail=None,
):
    """Generate the consolidated security report."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    secrets_detail = secrets_detail or []
    dangerous_detail = dangerous_detail or []

    def status(tool_name, code, skipped_msg):
        if code == 0:
            return "✅ PASS"
        if code == -1:
            return f"⏭️ SKIPPED ({skipped_msg})"
        return f"❌ FAIL ({code})"

    bandit_status = status("Bandit", bandit[0], "no Python files")
    safety_status = status("Safety", safety[0], "no requirements.txt")
    semgrep_status = status("Semgrep", semgrep[0], "no files")
    ruff_status = status("Ruff", ruff[0], "no Python files")
    cd_status = status("Cargo-Deny", cargo_deny[0], "not Rust")
    ca_status = status("Cargo-Audit", cargo_audit[0], "not Rust")

    report = f"""# Security Scan Report

**Target:** `{repo_path}`
**Date:** {now}
**Languages:** {', '.join(languages)}
**Scanner:** security-scan skill (universal-skills)

## Executive Summary

| Tool | Status | Issues Found |
|------|--------|-------------|
| Bandit (Python SAST) | {bandit_status} | {bandit[1].count(chr(91)) if bandit[0] != -1 else 'N/A'} |
| Safety (Dependency CVEs) | {safety_status} | N/A |
| Semgrep (Cross-language SAST) | {semgrep_status} | N/A |
| Ruff Security | {ruff_status} | {ruff[1].count(chr(10)) if ruff[0] != -1 else 'N/A'} |
| Cargo-Deny (Rust deps) | {cd_status} | N/A |
| Cargo-Audit (Rust CVEs) | {ca_status} | N/A |
| Secret Scan | {'✅ PASS' if secrets == 0 else f'❌ FAIL ({secrets})'} | {secrets} |
| Dangerous Code Scan | {'✅ PASS' if dangerous == 0 else f'❌ FAIL ({dangerous})'} | {dangerous} |

## Bandit Results (Python SAST)

```
{bandit[1] or bandit[2] or 'Not scanned (tool not installed or no Python files).'}
```

## Semgrep Results (Cross-language SAST)

```
{semgrep[1] or semgrep[2] or 'Not scanned (tool not installed).'}
```

## Ruff Security Results

```
{ruff[1] or ruff[2] or 'Not scanned (tool not installed).'}
```

## Dependency Security

### Safety (Python CVEs)
```
{safety[1] or safety[2] or 'Not scanned (tool not installed or no requirements.txt).'}
```

### Cargo-Deny (Rust Dependencies)
```
{cargo_deny[1] or cargo_deny[2] or 'Not scanned (not a Rust repo or tool not installed).'}
```

### Cargo-Audit (Rust CVEs)
```
{cargo_audit[1] or cargo_audit[2] or 'Not scanned (not a Rust repo or tool not installed).'}
```

## Secret Scan

**{secrets} potential secrets found.**

```
{chr(10).join(secrets_detail) if secrets_detail else 'No hardcoded secrets found.'}
```

## Dangerous Code Scan

**{dangerous} dangerous code patterns found.**

```
{chr(10).join(dangerous_detail) if dangerous_detail else 'No dangerous code patterns found.'}
```

## Recommendations

"""
    if bandit[0] == 0 and not bandit[1]:
        report += "- Bandit found no HIGH/CRITICAL Python security issues.\n"
    elif bandit[0] != -1 and bandit[0] != 0:
        report += "- 🔴 Bandit found HIGH/CRITICAL Python issues — review `security-bandit.txt`\n"
    if secrets == 0:
        report += "- No hardcoded secrets detected.\n"
    else:
        report += f"- 🔴 Found {secrets} potential secrets — review `secret-scan.txt` immediately\n"
    if dangerous == 0:
        report += "- No dangerous code patterns detected.\n"
    else:
        report += f"- 🔴 Found {dangerous} dangerous patterns — review `dangerous-code.txt`\n"
    report += "\n## Output Files\n\n"
    for fname in [
        "security-bandit.txt", "safety-report.json",
        "semgrep-report.json", "ruff-security.txt",
        "cargo-deny-report.txt", "cargo-audit-report.txt",
        "secret-scan.txt", "dangerous-code.txt",
    ]:
        fpath = repo_path / fname
        if fpath.is_file():
            report += f"- `{fname}` — {fpath.stat().st_size} bytes\n"
    report += f"\n---\n*Generated by security-scan skill v1.7.0*\n"
    return report


def main():
    parser = argparse.ArgumentParser(
        description="Run automated security scans on a repository."
    )
    parser.add_argument(
        "repo", nargs="?", default=".",
        help="Path to the repository to scan (default: current directory)",
    )
    parser.add_argument(
        "--full", action="store_true", default=False,
        help="Run all scans including cargo-deny and cargo-audit",
    )
    args = parser.parse_args()

    repo_path = Path(args.repo).resolve()

    if not repo_path.is_dir() or not (repo_path / ".git").is_dir():
        print(f"Error: {repo_path} is not a git repository.",
              file=sys.stderr)
        sys.exit(1)

    languages = detect_language(repo_path)
    print(f"Scanning: {repo_path}")
    print(f"Detected languages: {', '.join(languages)}")

    bandit_res = (0, "", "")
    safety_res = (0, "", "")
    semgrep_res = (0, "", "")
    ruff_res = (0, "", "")
    cargo_deny_res = (0, "", "")
    cargo_audit_res = (0, "", "")
    secrets_count = 0
    dangerous_count = 0
    secrets_detail = []
    dangerous_detail = []

    if "python" in languages:
        print("\n[1/8] Running Bandit...")
        bandit_res = run_bandit(repo_path)
        print("[2/8] Running Safety...")
        safety_res = run_safety(repo_path)
        print("[3/8] Running Semgrep...")
        semgrep_res = run_semgrep(repo_path)
        print("[4/8] Running Ruff Security...")
        ruff_res = run_ruff_security(repo_path)

    if "rust" in languages and args.full:
        print("[5/8] Running cargo-deny...")
        cargo_deny_res = run_cargo_deny(repo_path)
        print("[6/8] Running cargo-audit...")
        cargo_audit_res = run_cargo_audit(repo_path)

    print("[7/8] Scanning for secrets...")
    secrets_count, secrets_detail = scan_secrets(repo_path)
    print("[8/8] Scanning for dangerous code...")
    dangerous_count, dangerous_detail = scan_dangerous_code(repo_path)

    print("\nGenerating report...")
    report = generate_report(
        repo_path, languages, bandit_res, safety_res,
        semgrep_res, ruff_res, cargo_deny_res, cargo_audit_res,
        secrets_count, dangerous_count,
        secrets_detail, dangerous_detail,
    )

    report_path = repo_path / "SECURITY_SCAN_REPORT.md"
    with open(report_path, "w") as f:
        f.write(report)

    print(f"\nDone. Report: {report_path}")
    has_findings = any([
        bandit_res[0] != 0, semgrep_res[0] != 0, ruff_res[0] != 0,
        secrets_count > 0, dangerous_count > 0,
    ])
    sys.exit(1 if has_findings else 0)


if __name__ == "__main__":
    main()
