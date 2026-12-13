---
name: web-fetch
description: >-
  Compatibility alias that forwards one URL to the web-crawler skill with a
  page limit of one. Use when an existing workflow names web-fetch; prefer
  web-crawler for new work.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'ea124c5b436fdb740cf943dc5477d3d95e61175e091655623fc3afed27719992'
  version: '1.9.0'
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

<!-- spec:begin -->
## Goal

Compatibility alias that forwards one URL to the web-crawler skill with a page limit of one.

## Steps

1. Fetch a single page with `python scripts/fetch.py --url "https://example.org/page"`.
   - Run: `python scripts/fetch.py --url "https://example.org/page"`
   - Verify: The command exits 0 and prints one Document ID with its `cite` lines.
2. Check that the sibling crawler is present with `ls ../web-crawler/scripts/crawl.py`.
   - Run: `ls ../web-crawler/scripts/crawl.py`
   - Verify: The file is listed, since this alias loads it at run time.

## Outputs

- The file is listed, since this alias loads it at run time.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The command exits 0 and prints one Document ID with its `cite` lines | Stop, read the output of `python scripts/fetch.py --url "https://example.org/page"`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: The file is listed, since this alias loads it at run time | Restore the real `web-crawler` skill folder next to `web-fetch` and rerun. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `refused: <code>` and exit 2 | The operation refused the call | Read the code and change the request; do not fetch the page by another route. |
| `set ARBORA_URL and ARBORA_TOKEN` | The endpoint or token is missing | Export both values and rerun the command. |
| `crawler_unavailable` | The sibling `web-crawler/scripts/crawl.py` is missing | Restore the real `web-crawler` skill folder next to `web-fetch` and rerun. |
