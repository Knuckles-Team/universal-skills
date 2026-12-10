# US-CANVAS-DESIGN — Programmatic visual compositions with Canvas and SVG

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CREATIVE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/canvas-design/`
Part: skills.library — Skill library
Depends-on: HTML Canvas, SVG APIs.
Code: `tests/test_canvas_design.py`

## User Scenarios & Testing

### User Story 1 - Create visual designs with Canvas or SVG (Priority: P1)

A creative needs to create professional-grade visual compositions programmatically using HTML Canvas and SVG APIs for banners, social media assets, posters, or UI components.

**Acceptance Scenarios**.

1. **Given** a design brief, **When** the creative loads canvas-design, **Then** it creates visual compositions using either Canvas (raster-based, complex rendering/particle systems/pixel manipulation/gradient/masking/text) or SVG (vector-based, scalable/layered/interactive). The output is a self-contained HTML artifact with the visual composition.

## Edge Cases

- Canvas rendering fails: retry with different parameters.
- SVG generation fails: check SVG syntax and retry.
- Asset loading fails: use fallback colors or shapes.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-CANVAS-DESIGN-R001`, `US-CANVAS-DESIGN-R001.1` to `.5`.
- **FR-002**: The workflow supports both Canvas and SVG APIs. Rows: `US-CANVAS-DESIGN-R002`.
- **FR-003**: The workflow outputs self-contained HTML. Rows: `US-CANVAS-DESIGN-R003`.

## Success Criteria

- **SC-001**: The workflow creates visual compositions with Canvas or SVG. Rows: `US-CANVAS-DESIGN-R001.1` through `.5`.
- **SC-002**: Both Canvas and SVG approaches are supported. Rows: `US-CANVAS-DESIGN-R002`.

## Assumptions

- HTML Canvas and SVG APIs are available in the browser.
- The output is a self-contained HTML artifact.

## Why a new spec

No spec owns the canvas-design skill that creates programmatic visual compositions.

## Scope and interfaces

In scope: the canvas-design skill and its five steps.

Out of scope: the individual visual designs, the Canvas/SVG APIs, and the HTML artifact.
