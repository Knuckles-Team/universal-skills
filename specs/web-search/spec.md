# US-WEB-SEARCH — Web Search

Owner: universal-skills.

## Delivery mapping

Component: `universal_skills/skills/web-search/`
Code: `tests/test_web-search.py`

## User Scanners & Testing

### User Story 1 - Web Search (Priority: P1)

Search the web using various providers (DuckDuckGo, Google, Bing, Searxng) to
  find current information, news, and links. Use when the agent needs up-to-date
  context from the internet.

## Edge Cases

- Tool unavailable: check tool availability and retry.
- Execution fails: detect error and retry with correct command.

## Requirements

- **FR-001**: The skill executes its primary capability. Rows: `US-WEB-SEARCH-R001`, `US-WEB-SEARCH-R001.1` to `.31`.
- **FR-002**: The skill produces valid output with error handling. Rows: `US-WEB-SEARCH-R002`.
- **FR-003**: The skill handles failures gracefully. Rows: `US-WEB-SEARCH-R003`.

## Success Criteria

- **SC-001**: The skill performs its primary capability correctly. Rows: `US-WEB-SEARCH-R001.1` through `.31`.
- **SC-002**: Error handling works as documented. Rows: `US-WEB-SEARCH-R002`.

## Assumptions

- Required tools and dependencies are accessible.

## Why a new spec

No spec owned the web-search skill.

## Scope and interfaces

In scope: the web-search skill and its 4 execution steps.

Out of scope: the individual tools called by the skill.
