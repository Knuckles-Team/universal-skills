# US-BRAND-GUIDELINES — Build comprehensive brand identity systems

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CREATIVE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/brand-guidelines/`
Part: skills.library — Skill library
Depends-on: brand discovery, logo design, color palette, typography, imagery, voice/tone guidelines.
Code: `tests/test_brand_guidelines.py`

## User Scenarios & Testing

### User Story 1 - Build brand identity system with logo, colors, typography, voice (Priority: P1)

A creative needs to build coherent brand identity systems expressing a company's values, personality, and positioning through visual and verbal language. Covers brand foundation, logo system, color palette, typography scale, imagery/iconography, voice/tone, and usage examples.

**Acceptance Scanners**.

1. **Given** a company or product, **When** the creative loads brand-guidelines, **Then** it discovers the brand (mission, values, personality, positioning), creates logo concepts (primary mark, variations, clear space, minimum sizes, misuse), defines color palette (primary/secondary/neutral/semantic with hex/RGB/CMYK), builds typography scale (typefaces/weights/sizes/line heights/hierarchy), establishes imagery and iconography direction, defines voice and tone guidelines (brand personality/writing principles/do/don't), and provides usage examples across touchpoints.

## Edge Cases

- Brand info insufficient: ask user for more details.
- Logo design fails: retry with different approach.
- Color palette incoherent: adjust and retry.

## Requirements

- **FR-001**: The workflow invokes twelve steps. Rows: `US-BRAND-GUIDELINES-R001`, `US-BRAND-GUIDELINES-R001.1` to `.12`.
- **FR-002**: The workflow enforces complete brand foundation. Rows: `US-BRAND-GUIDELINES-R002`.
- **FR-003**: The workflow produces usage examples. Rows: `US-BRAND-GUIDELINES-R003`.

## Success Criteria

- **SC-001**: The workflow discovers, designs, defines, and documents. Rows: `US-BRAND-GUIDELINES-R001.1` through `.12`.
- **SC-002**: All seven brand components are covered. Rows: `US-BRAND-GUIDELINES-R002`.

## Assumptions

- Brand information is available or can be discovered.
- Design tools (or text-based descriptions) are available.

## Why a new spec

No spec owns the brand-guidelines skill that builds comprehensive brand identity systems.

## Scope and interfaces

In scope: the brand-guidelines skill and its twelve steps.

Out of scope: the individual brand assets, the design tools, and the brand foundation.
