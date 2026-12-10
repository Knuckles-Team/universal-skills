# US-CODE-ENHANCER-WORKFLOW — Parallel code enhancement and multi-domain deep-dive auditing

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/code-enhancer-workflow/`
Part: skills.library — Skill library
Depends-on: analysis-agent, security-agent, test-agent, doc-agent, synthesis-agent (specialist agents with tools).
Code: `tests/test_code_enhancer_workflow.py`

## User Scanners & Testing

### User Story 1 - Detect languages, run parallel analysis/linters/tests, deep audit, consolidate, persist (Priority: P1)

A dev-ops engineer needs parallel code enhancement and multi-domain deep-dive auditing: detect languages/build systems/linters/tests, run parallel analysis/linters/tests, run five deep audits (code analysis, security, documentation, concept traceability, UI), consolidate into a graded 0-100 report, and persist to the KG.

**Acceptance Scanners**.

1. **Given** a target project, ** When** the engineer loads code-enhancer-workflow, ** Then** it detects languages/build systems (analysis-agent, detect_language_artifacts names at least one primary language), runs parallel analysis/linters/tests (analysis/security/test agents, project_analysis/run_linters/run_tests artifacts exist with exit status), runs five deep audits (code/security/documentation/concept-traceability/UI, each *_artifacts present and non-empty), consolidates into graded report under specs/<feature>/ (ls lists report with prioritized TODO), and persists with graph_write (graph_query returns report node with grade).

## Edge Cases

- Language detection fails: retry with different project path.
- Linter test fails: fix and re-run.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps across five specialist agents in parallel mode. Rows: `US-CODE-ENHANCER-WORKFLOW-R001`, `US-CODE-ENHANCER-WORKFLOW-R001.1` to `.5`.
- **FR-002**: The workflow runs five deep audits in parallel. Rows: `US-CODE-ENHANCER-WORKFLOW-R002`.
- **FR-003**: The workflow produces a graded 0-100 report with prioritized TODO. Rows: `US-CODE-ENHANCER-WORKFLOW-R003`.

## Success Criteria

- **SC-001**: The workflow detects, runs parallel analysis, audits, consolidates, and persists. Rows: `US-CODE-ENHANCER-WORKFLOW-R001.1` through `.5`.
- **SC-002**: Five deep audits are executed. Rows: `US-CODE-ENHANCER-WORKFLOW-R002`.

## Assumptions

- The dev-ops-engineer agent is available.
- Unified Parallel Engine and rep_rm tools are accessible.

## Why a new spec

No spec owns the code-enhancer-workflow skill that runs parallel code enhancement and deep-dive auditing.

## Scope and interfaces

In scope: the code-enhancer-workflow skill and its five steps across five specialist agents.

Out of scope: the individual project files, the Unified Parallel Engine, and the rep_rm tools.
