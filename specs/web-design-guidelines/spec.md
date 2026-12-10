# US-WEB-DESIGN-GUIDELINES — Review UI code for Web Interface Guidelines compliance

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `WEBDEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/web-design-guidelines/`
Part: skills.library — Skill library
Depends-on: WebFetch, git ls-files, grep, curl.
Code: `tests/test_web_design_guidelines.py`

## User Scanners & Testing

### User Story 1 - Audit UI code against Web Interface Guidelines (Priority: P1)

A developer needs to review UI code for compliance with Vercel's Web Interface Guidelines: fetch the latest rules, resolve files to review, check against all rules, and output findings in terse file:line format.

**Acceptance Scanners**.

1. **Given** UI files to review, ** When** the developer loads web-design-guidelines, ** Then** it fetches the current rules (WebFetch from https://raw.githubusercontent.com/vercel-labs/web-interface-guidelines/main/command.md, text contains rule list and output format instructions), resolves files to review (git ls-files 'src/**/*.tsx', at least one path returned, user prompted when none given), reads each file and applies every rule (grep -n "quoted text" <file> confirms each finding), and reports findings in terse file:line format (every finding matches path:NN form).

## Edge Cases

- WebFetch returns error: use curl -sSL <url> as fallback.
- No files match pattern: run git ls-files | head -50, pick right extension.
- Findings lack line numbers: re-read with cat -n <file>.

## Requirements

- **FR-001**: The workflow invokes four steps: fetch rules, resolve files, check rules, report. Rows: `US-WEB-DESIGN-GUIDELINES-R001`, `US-WEB-DESIGN-GUIDELINES-R001.1` to `.4`.
- **FR-002**: The workflow enforces file:line format for all findings. Rows: `US-WEB-DESIGN-GUIDELINES-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-WEB-DESIGN-GUIDELINES-R003`.

## Success Criteria

- **SC-001**: The workflow fetches rules, resolves files, checks, and reports. Rows: `US-WEB-DESIGN-GUIDELINES-R001.1` through `.4`.
- **SC-002**: Findings are in file:line format. Rows: `US-WEB-DESIGN-GUIDELINES-R002`.

## Assumptions

- The Vercel Web Interface Guidelines URL is reachable.
- The project uses git and has source files tracked.

## Why a new spec

No spec owns the web-design-guidelines skill that audits UI code against Web Interface Guidelines.

## Scope and interfaces

In scope: the web-design-guidelines skill and its four steps.

Out of scope: the individual UI files, the Web Interface Guidelines rules, and the file:line report format.
