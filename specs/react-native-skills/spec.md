# US-REACT-NATIVE-SKILLS — React Native and Expo best practices

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `WEBDEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/react-native-skills/`
Part: skills.library — Skill library
Depends-on: React Native rules (list-performance-, animation-, navigation-, ui-).
Code: `tests/test_react_native_skills.py`

## User Scanners & Testing

### User Story 1 - Build performant React Native apps with Expo (Priority: Fl-1)

A developer needs React Native and Expo best practices for building performant mobile apps: list performance, animations, navigation, UI patterns, images/media, native modules, fonts, and monorepo structure.

**Acceptance Scanners**.

1. **Given** a React Native development task, **When** the developer loads react-native-skills, ** Then** it applies the rule categories in priority order (Priority 1: list-performance- CRITICAL, Priority 2: animation- HIGH, Priority 3: navigation- HIGH, Priority 4: ui- HIGH), and implements the change following the rules.

## Edge Cases

- Rule file missing: ask user for the relevant category.
- Implementation violates CRITICAL rule: fix and retry.

## Requirements

- **FR-001**: The workflow supports four rule categories in priority order. Rows: `US-REACT-NATIVE-SKILLS-R001`, `US-REACT-NATIVE-SKILLS-R001.1` to `.4`.
- **FR-002**: The workflow enforces Priority 1 list-performance- CRITICAL rules first. Rows: `US-REACT-NATIVE-SKILLS-R002`.
- **FR-003**: The workflow covers list performance, animation, navigation, and UI patterns. Rows: `US-REACT-NATIVE-SKILLS-R003`.

## Success Criteria

- **SC-001**: The workflow applies rules in priority order. Rows: `US-REACT-NATIVE-SKILLS-R001.1` through `.4`.
- **SC-002**: Priority 1 list-performance- rules are enforced first. Rows: `US-REACT-NATIVE-SKILLS-R002`.

## Assumptions

- React Native and Expo are installed in the project.
- Rule files are available in the skill directory.

## Why a new spec

No spec owns the react-native-skills skill that provides React Native and Expo best practices.

## Scope and interfaces

In scope: the react-native-skills skill and its four rule categories.

Out of scope: the individual React Native components, the Expo framework, and the rule files.
