# US-FIGMA — Import Figma assets, tokens, components, and motion into HyperFrames

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CREATIVE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/figma/`
Part: skills.library — Skill library
Depends-on: HyperFrames CLI, Figma API (FIGMA_TOKEN), Figma connector.
Code: `tests/test_figma.py`

## User Scenarios & Testing

### User Story 1 - Import Figma assets, tokens, components into HyperFrames video (Priority: P1)

A creative needs to bring Figma design assets into a HyperFrames video at build time: frozen locally under .media/, so renders never call Figma. Assets, tokens, and components go over REST with a token; motion and shader data need a Figma connector or a native export.

**Acceptance Scanners**.

1. **Given** a Figma file URL or fileKey:nodeId, **When** the creative loads figma, **Then** it checks the FIGMA_TOKEN exists, imports assets (hyperframes figma asset, SVG for vectors/PNG for raster), imports brand tokens (hyperframes figma tokens, printed entries into data-composition-variables), imports frames as HTML (hyperframes figma component, packaged under compositions/components/), and verifies against Figma's pixels (figma asset --format png).

## Edge Cases

- FIGMA_TOKEN missing: tell user how to make one and stop.
- BAD_TOKEN (401): make a new one.
- FORBIDDEN (403): check missing scope or file visibility.
- RATE_LIMITED (429): wait a minute or import fewer nodes.

## Requirements

- **FR-001**: The workflow invokes sixteen steps. Rows: `US-FIGMA-R001`, `US-FIGMA-R001.1` to `.16`.
- **FR-002**: The workflow enforces FIGMA_TOKEN verification before any import. Rows: `US-FIGMA-R002`.
- **FR-003**: The workflow enforces frozen .media/ cache (no live Figma calls in renders). Rows: `US-FIGMA-R003`.

## Success Criteria

- **SC-001**: The workflow imports assets, tokens, components, and motion. Rows: `US-FIGMA-R001.1` through `.16`.
- **SC-002**: FIGMA_TOKEN is verified before any import. Rows: `US-FIGMA-R002`.

## Assumptions

- HyperFrames CLI is available.
- FIGMA_TOKEN is configured in shell or project .env.
- Figma API is accessible.

## Why a new spec

No spec owns the figma skill that imports Figma assets, tokens, and components into HyperFrames.

## Scope and interfaces

In scope: the figma skill and its sixteen steps.

Out of scope: the individual Figma files, the Figma API, and the HyperFrames CLI.
