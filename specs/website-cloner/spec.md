# US-WEBSITE-CLONER — Reverse-engineer websites into Next.js/Tailwind/shadcn codebases

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `WEBDEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/website-cloner/`
Part: skills.library — Skill library
Depends-on: init_scaffold.py, component_spec_template.md, npx tsc, npm run dev.
Code: `tests/test_website_cloner.py`

## User Scanners & Testing

### User Story 1 - Pixel-perfect website clone into Next.js/Tailwind/shadcn (Priority: P1)

A developer needs to reverse-engineer and clone target URLs into pixel-perfect Next.js (App Router), TypeScript, Tailwind CSS v4, shadcn/ui codebases: scaffold, audit the target, extract assets/fonts/colors, write per-section specs, build each section, type-check, and compare against the target with side-by-side screenshots.

**Acceptance Scanners**.

1. **Given** one or more target URLs, ** When** the developer loads website-cloner, ** Then** it scaffolds (python scripts/init_scaffold.py in empty project, npm run build exits 0, ls src/app/layout.tsx lists file), audits the target (docs/research/PAGE_TOPOLOGY.md, # sections >= visual sections found), extracts assets (globals.css, public/, icons.tsx, ls lists downloaded assets), writes per-section specs (refs/component_spec_template.md, ls docs/research/components/*.spec.md lists one per section), builds each section (npx tsc --noEmit exits 0 after every section), and compares with side-by-side screenshots (npm run dev, spacing/hover transitions/font weights match, differences noted in spec).

## Edge Cases

- init_scaffold.py fails: check Node.js version and retry.
- npx tsc --noEmit fails: fix TypeScript errors and retry.
- Comparison screenshot fails: check dev server and retry.

## Requirements

- **FR-001**: The workflow invokes six steps. Rows: `US-WEBSITE-CLONER-R001`, `US-WEBSITE-CLONER-R001.1` to `.6`.
- **FR-002**: The workflow enforces npm run build exits 0 on scaffold. Rows: `US-WEBSITE-CLONER-R002`.
- **FR-003**: The workflow enforces npx tsc --noEmit exits 0 after every section. Rows: `US-WEBSITE-CLONER-R003`.

## Success Criteria

- **SC-001**: The workflow scaffolds, audits, extracts, writes specs, builds, and compares. Rows: `US-WEBSITE-CLONER-R001.1` through `.6`.
- **SC-002**: npm run build exits 0 on scaffold. Rows: `US-WEBSITE-CLONER-R002`.

## Assumptions

- Node.js and npm are installed.
- init_scaffold.py and component_spec_template.md are available.

## Why a new spec

No spec owns the website-cloner skill that reverse-engineers websites into Next.js/Tailwind/shadcn codebases.

## Scope and interfaces

In scope: the website-cloner skill and its six steps.

Out of scope: the individual target websites, the scaffold script, and the comparison tool.
