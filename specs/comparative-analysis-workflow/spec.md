# US-COMPARATIVE-ANALYSIS-WORKFLOW — Parallel comparative analysis and innovation extraction

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `RESEARCH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/comparative-analysis-workflow/`
Part: skills.library — Skill library
Depends-on: classification-agent, audit-agent, security-agent, innovation-agent, synthesis-agent (specialist agents with tools).
Code: `tests/test_comparative_analysis_workflow.py`

## User Scanners & Testing

### User Story 1 - Run parallel comparative analysis with innovation extraction (Priority: P1)

A researcher needs to run a parallel execution workflow for comparative analysis and innovation extraction: classify inputs, run six parallel analyses (codebase audit, architecture discovery, security check, documentation review, innovation extraction, concept cross reference), compute architecture gap analysis, compile a unified comparison report, and ingest into the KG.

**Acceptance Scanners**.

1. **Given** target codebases/papers, ** When** the researcher loads comparative-analysis-workflow, ** Then** it gathers inputs (classification-agent, pre_flight_config_artifacts lists every path, ls confirms each exists), classifies inputs (labels each as codebase or research with language ecosystem), runs six parallel analyses (audit/architecture/security/documentation/innovation/concept, each *_artifacts exists and non-empty), computes architecture gap analysis (at least one wiring opportunity or none found), compiles unified report under .specify/ (ls .specify/ shows report file), and ingests with graph_write (graph_query returns report node, temporary paths purged).

## Edge Cases

- Input path not found: ask user for valid path.
- Parallel analysis fails: retry with different analysis parameters.
- Gap analysis finds nothing: report none found and continue.

## Requirements

- **FR-001**: The workflow invokes six steps across five specialist agents in parallel mode. Rows: `US-COMPARATIVE-ANALYSIS-WORKFLOW-R001`, `US-COMPARATIVE-ANALYSIS-WORKFLOW-R001.1` to `.6`.
- **FR-002**: The workflow runs six parallel analyses. Rows: `US-COMPARATIVE-ANALYSIS-WORKFLOW-R002`.
- **FR-003**: The workflow compiles a unified comparison report with 0-100 scorecards. Rows: `US-COMPARATIVE-ANALYSIS-WORKFLOW-R003`.

## Success Criteria

- **SC-001**: The workflow classifies, runs parallel analyses, computes gaps, compiles, and ingests. Rows: `US-COMPARATIVE-ANALYSIS-WORKFLOW-R001.1` through `.6`.
- **SC-002**: Six parallel analyses are executed. Rows: `US-COMPARATIVE-ANALYSIS-WORKFLOW-R002`.

## Assumptions

- The research_coordinator agent is available.
- Unified Parallel Engine and rep_rm tools are accessible.

## Why a new spec

No spec owns the comparative-analysis-workflow skill that runs parallel comparative analysis.

## Scope and interfaces

In scope: the comparative-analysis-workflow skill and its six steps across five specialist agents.

Out of scope: the individual codebases, the Unified Parallel Engine, and the rep_rm tools.
