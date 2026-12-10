# US-WEB-ARTIFACTS — Frontend design, UI building, and artifact generation

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `WEBDEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/web-artifacts/`
Part: skills.library — Skill library
Depends-on: init-artifact.sh, bundle-artifact.sh (scripts).
Code: `tests/test_web_artifacts.py`

## User Scanners & Testing

### User Story 1 - Scaffold and bundle interactive React frontend artifacts (Priority: P1)

A developer needs to build frontend web artifacts: React/Tailwind/shadcn applications, Figma-based implementations, or brand-guideline-adherent UIs using init-artifact.sh and bundle-artifact.sh scripts.

**Acceptance Scanners**.

1. **Given** a frontend design request, ** When** the developer loads web-artifacts, ** Then** it identifies the design (core narrative, interactive depth, visual aesthetic per presets), applies artifact design principles (self-contained with CDNs, interactive data viz with D3/SVG, motion for meaning with GSAP, accessibility with high contrast), initializes the project (init-artifact.sh), and bundles the artifact (bundle-artifact.sh, single interactive HTML file).

## Edge Cases

- init-artifact.sh fails: check project structure and retry.
- bundle-artifact.sh fails: check dependencies and retry.
- CDN load fails: use local fallback.

## Requirements

- **FR-001**: The workflow invokes two steps: initialize and bundle. Rows: `US-WEB-ARTIFACTS-R001`, `US-WEB-ARTIFACTS-R001.1` to `.2`.
- **FR-002**: The workflow enforces self-contained artifact principle (CDNs for heavy libs). Rows: `US-WEB-ARTIFACTS-R002`.
- **FR-003**: The workflow enforces accessibility (high contrast, keyboard navigability). Rows: `US-WEB-ARTIFACTS-R003`.

## Success Criteria

- **SC-001**: The workflow initializes, implements, and bundles artifacts. Rows: `US-WEB-ARTIFACTS-R001.1` through `.2`.
- **SC-002**: Artifacts are self-contained with CDNs. Rows: `US-WEB-ARTIFACTS-R002`.

## Assumptions

- init-artifact.sh and bundle-artifact.sh scripts are available.

## Why a new spec

No spec owns the web-artifacts skill that builds and bundles frontend web artifacts.

## Scope and interfaces

In scope: the web-artifacts skill and its two steps.

Out of scope: the individual web artifacts, the scripts, and the CDN dependencies.
