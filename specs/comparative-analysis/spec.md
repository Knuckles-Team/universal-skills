# US-COMPARATIVE-ANALYSIS — Multi-modal comparative analysis engine across codebases and research

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `RESEARCH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/comparative-analysis/`
Part: skills.library — Skill library
Depends-on: analysis tools, C4 diagrams, concept registries, TRIZ, biomimicry.
Code: `tests/test_comparative_analysis.py`

## User Scanners & Testing

### User Story 1 - Evaluate codebases and research across 56+ metrics in 8 domains (Priority: P1)

A researcher needs a comprehensive multi-modal comparative analysis engine: evaluate governance, architecture, quality, security, testing, docs, and performance across 56+ industry-standard metrics organized into 8 analysis domains. Supports concept-ID-seeded cross-referencing, C4 diagram discovery/auto-generation, hot path identification, design pattern differential, and wiring opportunity synthesis.

**Acceptance Scanners**.

1. **Given** codebases and/or research papers to compare, ** When** the researcher loads comparative-analysis, ** Then** it selects the analysis mode (Codebase vs Codebase, Codebase vs Research, Paper vs Paper, Multi-domain), evaluates across 56+ metrics in 8 domains (governance, architecture, quality, security, testing, docs, performance, innovation), generates C4 diagrams (discovery/auto-generation), identifies hot paths, performs design pattern differential analysis, and synthesizes wiring opportunities.

## User Scanners & Testing

### Analysis Modes

- Codebase vs Codebase(s): Enterprise maturity comparison
- Codebase vs Research: Innovation integration potential
- Paper vs Paper: Methodology comparison
- Multi-domain: Cross-domain innovation extraction

## Edge Cases

- No input provided: ask user for valid targets.
- C4 diagram generation fails: note and continue with textual analysis.
- Hot path identification fails: try different analysis approach.

## Requirements

- **FR-001**: The workflow supports four analysis modes. Rows: `US-COMPARATIVE-ANALYSIS-R001`, `US-COMPARATIVE-ANALYSIS-R001.1` to `.4`.
- **FR-002**: The workflow evaluates across 56+ metrics in 8 domains. Rows: `US-COMPARATIVE-ANALYSIS-R002`.
- **FR-003**: The workflow generates C4 diagrams and identifies hot paths. Rows: `US-COMPARATIVE-ANALYSIS-R003`.

## Success Criteria

- **SC-001**: The workflow selects mode, evaluates metrics, generates diagrams, and synthesizes. Rows: `US-COMPARATIVE-ANALYSIS-R001.1` through `.4`.
- **SC-002**: 56+ metrics across 8 domains are evaluated. Rows: `US-COMPARATIVE-ANALYSIS-R002`.

## Assumptions

- Analysis tools and C4 diagram generators are accessible.

## Why a new spec

No spec owns the comparative-analysis skill that performs multi-modal comparative analysis across codebases and research.

## Scope and interfaces

In scope: the comparative-analysis skill and its four analysis modes.

Out of scope: the individual codebases, research papers, the C4 diagrams, and the analysis metrics.
