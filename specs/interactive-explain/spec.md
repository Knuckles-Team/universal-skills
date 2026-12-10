# US-INTERACTIVE-EXPLAIN — Generate interactive HTML/JS code explanations

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/interactive-explain/`
Part: skills.library — Skill library
Depends-on: pure-prompt capability (no bundled script).
Code: `tests/test_interactive_explain.py`

## User Scenarios & Testing

### User Story 1 - Generate interactive HTML/JS explanations (Priority: P1)

A developer needs an interactive HTML/JS artifact to explain logic or concepts. The skill generates a self-contained HTML file with vanilla JS (no external libraries) that renders in a browser.

**Acceptance Scenarios**:.

1. **Given** a concept or code snippet, ** When** the skill runs, ** Then** it reads the source, states the logic in one sentence, writes a self-contained explain.html, verifies no external assets are loaded, and opens the file in a browser with python3 -m http.server.

### User Story 2 - Enforce self-contained HTML (Priority: P1)

The HTML file must have no external dependencies — no CDN libraries, no external fonts, no external scripts.

**Acceptance Scenarios**:.

1. **Given** the generated explain.html, ** When** the test verifies, ** Then** it runs `grep -nE "<script src|<link .*href=\"http" explain.html` and finds no matches.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares three failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** a blank page (JS error), ** When** the skill detects this, ** Then** it opens the browser console, fixes the reported line, and reloads.
2. **Given** external assets loaded (CDN), ** When** the skill detects this, ** Then** it removes the reference and replaces with inline vanilla JS/CSS.
3. **Given** controls do nothing (event handlers before DOM ready), ** When** the skill detects this, ** Then** it moves the script to end of `<body>` or wraps in DOMContentLoaded.

## Edge Cases

- Blank page (JS error): fix the reported line.
- External assets: replace with inline vanilla JS/CSS.
- Controls do nothing: move script to end of `<body>`.

## Requirements

- **FR-001**: The skill reads source, identifies logic, and writes explain.html. Rows: `US-INTERACTIVE-EXPLAIN-R001`, `US-INTERACTIVE-EXPLAIN-R001.1` to `.3`.
- **FR-002**: The skill enforces no external dependencies. Rows: `US-INTERACTIVE-EXPLAIN-R002`.
- **FR-003**: The skill has three failure recovery cases. Rows: `US-INTERACTIVE-EXPLAIN-R003`, `US-INTERACTIVE-EXPLAIN-R003.1` to `.3`.

## Success Criteria

- **SC-001**: The skill generates a self-contained explain.html. Rows: `US-INTERACTIVE-EXPLAIN-R001.1` through `.3`.
- **SC-002**: The HTML has no external assets. Rows: `US-INTERACTIVE-EXPLAIN-R002`.

## Assumptions

- A browser or python3 -m http.server is available.
- grep, cat, and basic Unix tools are available.

## Why a new spec

No spec owns the interactive-explain capability that generates interactive HTML/JS code explanations.

## Scope and interfaces

In scope: the interactive-explain skill, its three steps, and three failure recovery cases.

Out of scope: the browser, the concept being explained, and the specific code.
