# US-NEWS-EVENT-DETECTOR — Search, crawl, and audit news events

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/news-event-detector/`
Part: skills.library — Skill library
Depends-on: web-search, web-crawler, citation-auditor (atomic skills).
Code: `tests/test_news_event_detector.py`

## User Scenarios & Testing

### User Story 1 - Search, crawl, and audit news events for a universe (Priority: P1)

A researcher needs to search and crawl the web for market-relevant news events for a supplied universe, then audit the citations for reachability and sourcing. The workflow does not classify sentiment or place trades.

**Acceptance Scenarios**.

1. **Given** a ticker/universe and lookback window, **When** the workflow runs, **Then** it invokes web-search (returns news_source_packet), web-crawler (returns raw_news_documents), and citation-auditor (returns citation_audit), and returns the audited news events.

### User Story 2 - Enforce no sentiment classification (Priority: P1)

The workflow does not classify sentiment or place trades.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads it, **Then** it finds the explicit "does not classify sentiment or place trades" statement.

## Edge Cases

- Search returns no events: widen lookback window, verify ticker spelling, re-invoke.
- Crawler returns empty pages: drop unreachable URLs, crawl remaining sources.
- Citation audit marks sources unreachable: replace flagged sources with alternatives, re-run audit.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-NEWS-EVENT-DETECTOR-R001`, `US-NEWS-EVENT-DETECTOR-R001.1` to `.3`.
- **FR-002**: The workflow enforces no sentiment classification. Rows: `US-NEWS-EVENT-DETECTOR-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-NEWS-EVENT-DETECTOR-R003`.

## Success Criteria

- **SC-001**: The workflow searches, crawls, and audits news events. Rows: `US-NEWS-EVENT-DETECTOR-R001.1` through `.3`.
- **SC-002**: No sentiment classification occurs. Rows: `US-NEWS-EVENT-DETECTOR-R002`.

## Assumptions

- web-search, web-crawler, and citation-auditor atomic skills are available.

## Why a new spec

No spec owns the news-event-detector workflow that searches, crawls, and audits news events.

## Scope and interfaces

In scope: the news-event-detector workflow skill and its three steps.

Out of scope: the individual news sources, the web search engine, and the citation audit system.
