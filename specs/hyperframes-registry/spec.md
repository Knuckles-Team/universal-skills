# US-HYPERFRAMES-REGISTRY — Find and install 450+ ready-made HyperFrames blocks

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CREATIVE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/hyperframes-registry/`
Part: skills.library — Skill library
Depends-on: HyperFrames CLI (catalog, add), local search index, on-device meaning index.
Code: `tests/test_hyperframes_registry.py`

## User Scenarios & Testing

### User Story 1 - Search and install ready-made HyperFrames blocks (Priority: P1)

A creative needs to use ~450 ready-made HyperFrames blocks and components: transitions, overlays, titles, kinetic type, captions, charts, map overlays, 3D, camera moves. Search is catalog, install is add.

**Acceptance Scenarios**.

1. **Given** a visual effect needed, **When** the creative loads hyperframes-registry, **Then** it searches (npx hyperframes catalog --query "<query>" --json, English query indexed in English, local search sends nothing, --on-device for meaning-based ranking), installs (npx hyperframes add <name> --json, prints written files and mount snippet), and reports gaps (npx hyperframes feedback --search-miss "<query>" --wanted "<the move>" --tier <tier>) if nothing fits.

## Edge Cases

- Nothing fits: report before hand-building.
- On-device download needed: offer to user, let them decide.
- Stale index: refresh with --on-device.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-HYPERFRAMES-REGISTRY-R001`, `US-HYPERFRAMES-REGISTRY-R001.1` to `.4`.
- **FR-002**: The workflow enforces English queries for catalog search. Rows: `US-HYPERFRAMES-REGISTRY-R002`.
- **FR-003**: The workflow enforces gap reporting when nothing fits. Rows: `US-HYPERFRAMES-REGISTRY-R003`.

## Success Criteria

- **SC-001**: The workflow searches, installs, and reports gaps. Rows: `US-HYPERFRAMES-REGISTRY-R001.1` through `.4`.
- **SC-002**: English queries are used for catalog search. Rows: `US-HYPERFRAMES-REGISTRY-R002`.

## Assumptions

- HyperFrames CLI is installed and accessible.
- Local search index is available; on-device index is optional.

## Why a new spec

No spec owns the hyperframes-registry skill that finds and installs ready-made HyperFrames blocks.

## Scope and interfaces

In scope: the hyperframes-registry skill and its four steps.

Out of scope: the individual registry items, the HyperFrames CLI, and the search index.
