# US-BRAND-IDENTITY-GENERATOR — Generate brand identity system and visual mockups

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SOCIAL-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/brand-identity-generator/`
Part: skills.library — Skill library
Depends-on: brand-guidelines, canvas-design (specialist agents with tools).
Code: `tests/test_brand_identity_generator.py`

## User Scenarios & Testing

### User Story 1 - Generate brand identity with visual asset mockups (Priority: P1)

A content orchestrator needs to generate a comprehensive brand identity system (logo concepts, color palette, typography, imagery, voice/tone) and render matching visual asset mockups. This workflow does not publish or register trademarks.

**Acceptance Scenarios**.

1. **Given** a brand name, mission, target audience, and visual constraints, **When** the orchestrator loads brand-identity-generator, **Then** it collects all four inputs into an inputs file (brand-inputs.md), generates the brand identity system with brand-guidelines (brand_identity_system covers name, positioning, audience, visual rules), and renders matching visual asset mockups with canvas-design (at least one asset listed, ls shows rendered files).

## Edge Cases

- Missing brand input: ask user for the missing field.
- Brand guidelines generation fails: retry with different parameters.
- Canvas design fails: retry with simpler design.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-BRAND-IDENTITY-GENERATOR-R001`, `US-BRAND-IDENTITY-GENERATOR-R001.1` to `.3`.
- **FR-002**: The workflow enforces all four inputs before any skill runs. Rows: `US-BRAND-IDENTITY-GENERATOR-R002`.
- **FR-003**: The workflow does not publish or register trademarks. Rows: `US-BRAND-IDENTITY-GENERATOR-R003`.

## Success Criteria

- **SC-001**: The workflow collects, generates brand identity, and renders mockups. Rows: `US-BRAND-IDENTITY-GENERATOR-R001.1` through `.3`.
- **SC-002**: All four inputs are written before any skill runs. Rows: `US-BRAND-IDENTITY-GENERATOR-R002`.

## Assumptions

- The content-orchestrator agent is available.
- brand-guidelines and canvas-design skills are accessible.

## Why a new spec

No spec owns the brand-identity-generator skill that generates brand identity systems and visual mockups.

## Scope and interfaces

In scope: the brand-identity-generator skill and its three steps.

Out of scope: the individual brand assets, the brand-guidelines skill, and the canvas-design skill.
