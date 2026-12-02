# US-WEB-FETCH — web-fetch

Owner: universal-skills.

## Delivery mapping

Component: `universal_skills/skills/web-fetch/`
Code: `tests/test_web-fetch.py`

## User Scanners & Testing

### User Story 1 - web-fetch (Priority: P1)

Compatibility alias for the consolidated web-crawler single-page workflow.
  Use when an existing workflow names web-fetch; prefer web-crawler for new
  fetch, crawl, sitemap, rendered-page, or Arbora

## Edge Cases

- Tool unavailable: check tool availability and retry.
- Execution fails: detect error and retry with correct command.

## Requirements

- **FR-001**: The skill executes its primary capability. Rows: `US-WEB-FETCH-R001`, `US-WEB-FETCH-R001.1` to `.31`.
- **FR-002**: The skill produces valid output with error handling. Rows: `US-WEB-FETCH-R002`.
- **FR-003**: The skill handles failures gracefully. Rows: `US-WEB-FETCH-R003`.

## Success Criteria

- **SC-001**: The skill performs its primary capability correctly. Rows: `US-WEB-FETCH-R001.1` through `.31`.
- **SC-002**: Error handling works as documented. Rows: `US-WEB-FETCH-R002`.

## Assumptions

- Required tools and dependencies are accessible.

## Why a new spec

No spec owned the web-fetch skill.

## Scope and interfaces

In scope: the web-fetch skill and its 3 execution steps.

Out of scope: the individual tools called by the skill.
