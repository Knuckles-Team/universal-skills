# US-HYPERFRAMES-CLI — HyperFrames CLI: scaffold, check, edit, preview, render, share

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CREATIVE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/hyperframes-cli/`
Part: skills.library — Skill library
Depends-on: HyperFrames CLI (npx hyperframes), FFmpeg, Node.js 22+.
Code: `tests/test_hyperframes_cli.py`

## User Scenarios & Testing

### User Story 1 - Use HyperFrames CLI for all video jobs (Priority: P1)

A creative needs to run HyperFrames CLI commands: scaffold, check frames, edit timelines, preview, render, share, and project history. Read JSON and recover from failures. Every command has --help; most take --json, and a failure prints ✗ …, a Fix: line, and exits non-zero.

**Acceptance Scenarios**.

1. **Given** a HyperFrames project, **When** the creative loads hyperframes-cli, **Then** it uses commands by job: start (init, capture), read (info, compositions, timeline --json, docs), check (lint, check --json), look (snapshot, keyframes, compare, audio), edit (timeline with move/trim/split/set/duplicate/delete/apply/undo/ids), reuse (catalog, add from /hyperframes-registry), media (media-treatment, grade-compare, remove-background, tts, transcribe, beats, normalize-audio), show/ship (preview, present, render, share, publish, cloud, lambda, cloudrun), desktop (open, catch-up), upkeep (doctor, browser, upgrade, usage, clean, feedback).

## Edge Cases

- Command fails: check --json output for Fix: line.
- JSON result has _meta.updateNotice: pass to user once per conversation.
- Deprecated commands (validate/inspect/layout): use check.

## Requirements

- **FR-001**: The workflow supports ten command categories. Rows: `US-HYPERFRAMES-CLI-R001`, `US-HYPERFRAMES-CLI-R001.1` to `.10`.
- **FR-002**: The workflow enforces --json output for all commands. Rows: `US-HYPERFRAMES-CLI-R002`.
- **FR-003**: The workflow skips deprecated aliases. Rows: `US-HYPERFRAMES-CLI-R003`.

## Success Criteria

- **SC-001**: The workflow supports all command categories. Rows: `US-HYPERFRAMES-CLI-R001.1` through `.10`.
- **SC-002**: All commands use --json output. Rows: `US-HYPERFRAMES-CLI-R002`.

## Assumptions

- HyperFrames CLI is installed and accessible.
- Node.js 22+ and FFmpeg are available.

## Why a new spec

No spec owns the hyperframes-cli skill that manages HyperFrames CLI commands.

## Scope and interfaces

In scope: the hyperframes-cli skill and its ten command categories.

Out of scope: the individual CLI commands, the HyperFrames CLI, and the project files.
