---
name: web-fetch
description: >-
  Compatibility alias that forwards one URL to the web-crawler skill with a
  page limit of one. Use when an existing workflow names web-fetch; prefer
  web-crawler for new work.
license: MIT
metadata:
  version: '1.7.0'
  author: Knuckles-Team
  domain: research
  skill_type: skill
  tags: [web, fetch, compatibility, web-crawler]
---

# Web Fetch Compatibility Alias

Use `web-crawler` for all new work. This alias keeps existing single-page
commands working and holds no code beyond the forward.

```bash
python scripts/fetch.py --url "https://example.org/page"
```

The command runs `web-crawler` with that one URL and `max_pages` 1, so it makes
one `research.web` call and prints the Document ID with its citations. It needs
the same `ARBORA_URL` and `ARBORA_TOKEN` as `web-crawler`.

## Steps

1. Fetch a single page with `python scripts/fetch.py --url "https://example.org/page"`. Verify that the command exits 0 and prints one Document ID with its `cite` lines.
2. Check that the sibling crawler is present with `ls ../web-crawler/scripts/crawl.py`. Verify that the file is listed, since this alias loads it at run time.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `refused: <code>` and exit 2 | The operation refused the call | Read the code and change the request; do not fetch the page by another route. |
| `set ARBORA_URL and ARBORA_TOKEN` | The endpoint or token is missing | Export both values and rerun the command. |
| `crawler_unavailable` | The sibling `web-crawler/scripts/crawl.py` is missing | Restore the real `web-crawler` skill folder next to `web-fetch` and rerun. |
