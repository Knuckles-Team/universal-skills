# US-THEME-FACTORY — Generate design themes and token systems

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `WEBDEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/theme-factory/`
Part: skills.library — Skill library
Depends-on: CSS variables, design tokens, theme switching.
Code: `tests/test_theme_factory.py`

## User Scanners & Testing

### User Story 1 - Create design themes using tokens-first approach (Priority: P1)

A designer needs to create design themes and token systems: define primitive tokens (base colors, spacing, typography), semantic tokens (purpose-driven roles), and generate complete theme files with light/dark mode support.

**Acceptance Scanners**.

1. **Given** a design theme request, ** When** the designer loads theme-factory, ** Then** it defines primitive tokens (:root with base colors, spacing, typography without semantic meaning), defines semantic tokens ([data-theme="light"] with purpose-driven roles: bg-primary, text-primary, etc.), and outputs a complete theme file with CSS variables for instant theme switching.

## Edge Cases

- Primitive tokens missing: define base values first.
- Semantic mapping incomplete: add missing roles and retry.
- Theme file output fails: check CSS syntax and retry.

## Requirements

- **FR-001**: The workflow invokes two token layers: primitive and semantic. Rows: `US-THEME-FACTORY-R001`, `US-THEME-FACTORY-R001.1` to `.2`.
- **FR-002**: The workflow enforces tokens-first approach (CSS variables, not hardcoded values). Rows: `US-THEME-FACTORY-R002`.
- **FR-003**: The workflow supports light/dark mode switching. Rows: `US-THEME-FACTORY-R003`.

## Success Criteria

- **SC-001**: The workflow defines primitive and semantic tokens. Rows: `US-THEME-FACTORY-R001.1` through `.2`.
- **SC-002**: CSS variables are used, not hardcoded values. Rows: `US-THEME-FACTORY-R002`.

## Assumptions

- The output is a CSS file with custom properties.

## Why a new spec

No spec owns the theme-factory skill that generates design themes and token systems.

## Scope and interfaces

In scope: the theme-factory skill and its two token layers.

Out of scope: the individual theme files, the CSS custom properties, and the light/dark mode switching.
