---
name: news-event-detector
description: >-
  Search and crawl the web for market-relevant news events for a supplied
  universe, then audit the citations for reachability and sourcing. Use when a
  researcher wants a sourced feed of detected news events; this workflow does
  not classify sentiment or place trades.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '3a77bae068470b7c616bdbd2fdcd81c1a6051d2e52b72b5a749f6e78c5cdb67a'
  version: '1.9.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: finance-workflows
  requires: []
  agent: quant-workflow-orchestrator
  team_config:
    name: news-event-detector-team
    task_pattern: sourced news-event discovery and citation audit
    execution_mode: sequential
    specialist_ids:
      - web-search
      - web-crawler
      - citation-auditor
  tags: [finance, news, research]
  concept: CONCEPT:EE-011
---

# News Event Detector Workflow

Compose the named atomic skills without adding sentiment-scoring logic here.

## Inputs

Provide the ticker/universe and the lookback window.

<!-- spec:begin -->
## Goal

Search and crawl the web for market-relevant news events for a supplied universe, then audit the citations for reachability and sourcing.

## Steps

1. Invoke `$web-search` with the ticker or universe and lookback window.
   - Run: `$web-search`
   - Verify: The result contains a non-empty `news_source_packet`.
2. Invoke `$web-crawler` with `news_source_packet`.
   - Run: `$web-crawler`
   - Verify: The result contains a non-empty `raw_news_documents`.
3. Invoke `$citation-auditor` with `raw_news_documents`.
   - Run: `$citation-auditor`
   - Verify: The result contains a non-empty `citation_audit`.

## Outputs

- The result contains a non-empty `citation_audit`.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The result contains a non-empty `news_source_packet` | Widen the lookback window, verify the ticker spelling, and re-invoke `$web-search` |
| Step 2 fails | The check did not hold: The result contains a non-empty `raw_news_documents` | Drop the unreachable URLs from `news_source_packet` and crawl the remaining sources with `$web-crawler` |
| Step 3 fails | The check did not hold: The result contains a non-empty `citation_audit` | Replace the flagged sources with alternatives from the search packet and re-run `$citation-auditor` |
<!-- spec:end -->

### Step 0: web-search [skill: web-search]

Invoke `$web-search` with the workflow inputs to locate candidate
news events for the universe.

Expected: `news_source_packet`

### Step 1: web-crawler [skill: web-crawler] [depends_on: Step 0]

Invoke `$web-crawler` with `news_source_packet` to fetch the full
content of the detected articles.

Expected: `raw_news_documents`

### Step 2: citation-auditor [skill: citation-auditor] [depends_on: Step 1]

Invoke `$citation-auditor` with `raw_news_documents` to audit
reachability and sourcing.

Expected: `citation_audit`

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Search returns no events | Lookback window too narrow or ticker misspelled | Widen the lookback window, verify the ticker spelling, and re-invoke `$web-search` |
| Crawler returns empty pages | Source blocks fetching or URL is dead | Drop the unreachable URLs from `news_source_packet` and crawl the remaining sources with `$web-crawler` |
| Citation audit marks sources unreachable | Articles moved or paywalled | Replace the flagged sources with alternatives from the search packet and re-run `$citation-auditor` |

## Output

Return `raw_news_documents` and `citation_audit`. Does not classify sentiment or
place trades.

## Execution

- **Run first:** Step 0 — `$web-search`.
- **After level 0:** Step 1 — `$web-crawler`.
- **After level 1:** Step 2 — `$citation-auditor`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
