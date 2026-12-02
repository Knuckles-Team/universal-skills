# US-WEB-CRAWLER — Web Crawler Skill

Owner: universal-skills.

## Delivery mapping

Component: `universal_skills/skills/web-crawler/`
Code: `tests/test_web-crawler.py`

## User Scanners & Testing

### User Story 1 - Web Crawler Skill (Priority: P1)

Bounded, privacy-aware website and sitemap crawler with AgentConfig-managed
  egress, TLS, output confinement, and optional Arbora document ingestion. Use
  when fetching one page, crawling a site or

## Edge Cases

- Tool unavailable: check tool availability and retry.
- Execution fails: detect error and retry with correct command.

## Requirements

- **FR-001**: The skill executes its primary capability. Rows: `US-WEB-CRAWLER-R001`, `US-WEB-CRAWLER-R001.1` to `.31`.
- **FR-002**: The skill produces valid output with error handling. Rows: `US-WEB-CRAWLER-R002`.
- **FR-003**: The skill handles failures gracefully. Rows: `US-WEB-CRAWLER-R003`.

## Success Criteria

- **SC-001**: The skill performs its primary capability correctly. Rows: `US-WEB-CRAWLER-R001.1` through `.31`.
- **SC-002**: Error handling works as documented. Rows: `US-WEB-CRAWLER-R002`.

## Assumptions

- Required tools and dependencies are accessible.

## Why a new spec

No spec owned the web-crawler skill.

## Scope and interfaces

In scope: the web-crawler skill and its 9 execution steps.

Out of scope: the individual tools called by the skill.
