# US-SKILL-CATALOG-AUDITOR — Audit a skill catalog for quality and integrity

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `AGENT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/skill-catalog-auditor/`
Part: skills.library — Skill library
Depends-on: audit_catalog.py script, universal_skills directory.
Code: `tests/test_skill_catalog_auditor.py`

## User Scanners & Testing

### User Story 1 - Audit skill catalog for routing quality, atomicity, and integrity (Priority: P1)

An operator needs to audit a skill catalog for routing quality, atomicity, workflow DAG integrity, placeholder content, team-config drift, broken resource links, and taxonomy consistency: run a deterministic read-only assessment across canonical SKILL.md files, produce a JSON or markdown report.

**Acceptance Scanners**.

1. **Given** a skill catalog to audit, ** When** the operator loads skill-catalog-auditor, ** Then** it changes to the repository root (cd <repo root>, verifies universal_skills lists domain directories), runs audit_catalog.py (python scripts/audit_catalog.py universal_skills, --format json for automation or --format markdown --output <path> for review), and produces a complete per-skill quality report (structural errors only fail by default; use --fail-on warning for fully clean catalog).

## Edge Cases

- No universal_skills directory: ask user for the repo root.
- Audit returns structural errors: list them and exit.
- JSON format invalid: check script output and retry.

## Requirements

- **FR-001**: The workflow invokes one audit step with report output. Rows: `US-SKILL-CATALOG-AUDITOR-R001`, `US-SKILL-CATALOG-AUDITOR-R001.1` to `.5`.
- **FR-002**: The workflow excludes bundled assets and generated graphs. Rows: `US-SKILL-CATALOG-AUDITOR-R002`.
- **FR-003**: The workflow supports JSON and markdown output formats. Rows: `US-SKILL-CATALOG-AUDITOR-R003`.

## Success Criteria

- **SC-001**: The workflow audits the catalog and produces a report. Rows: `US-SKILL-CATALOG-AUDITOR-R001.1` through `.5`.
- **SC-002**: Assets and graphs are excluded from catalog counts. Rows: `US-SKILL-CATALOG-AUDITOR-R002`.

## Assumptions

- audit_catalog.py script is available.
- The universal_skills directory structure is correct.

## Why a new spec

No spec owns the skill-catalog-auditor skill that audits skill catalogs for quality and integrity.

## Scope and interfaces

In scope: the skill-catalog-auditor skill and its audit + report steps.

Out of scope: the individual skill files, the audit script internals, and the generated reports.
