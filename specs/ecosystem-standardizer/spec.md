# US-ECOSYSTEM-STANDARDIZER — Unified ecosystem standardization with drift report and scorecards

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/ecosystem-standardizer/`
Depends-on: repository-manager-mcp (tools).
Code: `tests/test_ecosystem_standardizer.py`

## User Scanners & Testing

### User Story 1 - Audit the Arbora ecosystem for structural drift with per-project scorecards (Priority: P1)

An operator needs a unified ecosystem standardization workflow: audit all Arbora ecosystem projects for structural drift, generate missing standardized files, migrate environment variables, extract MCP subdirectories, and create standard test suites. Produces a comprehensive drift report with per-project scorecards.

**Acceptance Scanners**.

1. **Given** an ecosystem to audit, ** When** the operator loads ecosystem-standardizer, ** Then** it audits all projects (repository-manager-mcp, checks for all 14 mandatory root files: README.md, CHANGELOG.md, AGENTS.md, pyproject.toml, requirements.txt, .pre-commit-config.yaml, .bumpversion.cfg, .gitignore, .gitattributes, etc.), generates missing files, migrates environment variables, extracts MCP subdirectories, creates standard test suites, and produces a drift report with per-project scorecards.

## Edge Cases

- Project not found: skip and note.
- File generation fails: check permissions and retry.
- Scorecard generation fails: retry with different template.

## Requirements

- **FR-001**: The workflow invokes audit, generate, migrate, extract, and report steps. Rows: `US-ECOSYSTEM-STANDARDIZER-R001`, `US-ECOSYSTEM-STANDARDIZER-R001.1` to `.5`.
- **FR-002**: The workflow checks for 14 mandatory root files. Rows: `US-ECOSYSTEM-STANDARDIZER-R002`.
- **FR-003**: The workflow produces per-project scorecards. Rows: `US-ECOSYSTEM-STANDARDIZER-R003`.

## Success Criteria

- **SC-001**: The workflow audits, generates, migrates, extracts, and reports. Rows: `US-ECOSYSTEM-STANDARDIZER-R001.1` through `.5`.
- **SC-002**: All 14 mandatory root files are checked. Rows: `US-ECOSYSTEM-STANDARDIZER-R002`.

## Assumptions

- repository-manager-mcp is accessible.
- The Arbora ecosystem checkout is available.

## Why a new spec

No spec owns the ecosystem-standardizer skill that audits the Arbora ecosystem for structural drift.

## Scope and interfaces

In scope: the ecosystem-standardizer skill and its audit/generate/migrate/extract/report pipeline.

Out of scope: the individual agent-package projects, the repository-manager-mcp, and the standardized files.
