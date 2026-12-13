---
name: web-crawler
description: >-
  Search the web or fetch named pages through the served research.web
  operation, which stores each page as a cited Document. Use when a task needs
  page content, a documentation site or search results brought into Arbora.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '8c8ea8a006b55f27c706337cacd8ec330b4ce1fd676148b7a080dc13033cd7ec'
  version: '1.9.0'
  author: Knuckles-Team
  domain: research
  skill_type: skill
  tags: [web, crawler, research, documents, arbora]
---
# Web Crawler Skill

`scripts/crawl.py` is a thin client for the served `research.web` operation.
The operation searches, selects, fetches under the connector's robots, rate and
size policy, stores each page as a Document and returns its citations. The skill
holds no fetch, render, crawl or extraction code of its own.

```bash
python scripts/crawl.py --query "vector index tuning"
python scripts/crawl.py --urls https://docs.example.org/guide/ --max-pages 5
```

Arguments map one to one onto the operation: `--query` to `query`, `--urls`
(comma separated) to `urls`, `--backend` to `backend` and `--max-pages` to
`max_pages`. The run prints each Document ID with its citations. With
`--output-dir` it also writes one markdown file per cited page, named by the
first eight characters of the SHA-256 of the page URL, holding the stored chunk
text of that Document.

The endpoint and token come from `ARBORA_URL` and `ARBORA_TOKEN`. A refused call
prints `refused: <code>` and exits 2. The skill never falls back to a local fetch.

<!-- spec:begin -->
## Goal

Search the web or fetch named pages through the served research.web operation, which stores each page as a cited Document.

## Steps

1. Choose a `--query` or a list of `--urls`.
   - Run: `--query`
   - Verify: `python scripts/crawl.py --help` lists `--query`, `--urls`, `--backend`, `--max-pages` and `--output-dir`.
2. Set `ARBORA_URL` and `ARBORA_TOKEN` in the environment.
   - Run: `ARBORA_URL`
   - Verify: Both are non-empty with `test -n "$ARBORA_URL" && test -n "$ARBORA_TOKEN"`.
3. Run `python scripts/crawl.py --urls https://docs.example.org/guide/ --max-pages 5`.
   - Run: `python scripts/crawl.py --urls https://docs.example.org/guide/ --max-pages 5`
   - Verify: The command exits 0 and prints one line per Document ID followed by its `cite` lines.
4. When page files are needed, add `--output-dir <dir>` and run again.
   - Run: `--output-dir <dir>`
   - Verify: `ls <dir>` lists one eight-character `.md` file per cited page.

## Outputs

- `ls <dir>` lists one eight-character `.md` file per cited page.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `python scripts/crawl.py --help` lists `--query`, `--urls`, `--backend`, `--max-pages` and `--output-dir` | Pass a `--query` or one or more `--urls`. |
| Step 2 fails | The check did not hold: Both are non-empty with `test -n "$ARBORA_URL" && test -n "$ARBORA_TOKEN"` | Export both values for the run and rerun the command. |
| Step 3 fails | The check did not hold: The command exits 0 and prints one line per Document ID followed by its `cite` lines | Stop, read the output of `python scripts/crawl.py --urls https://docs.example.org/guide/ --max-pages 5`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `ls <dir>` lists one eight-character `.md` file per cited page | Rerun after the operation reports the Document as enriched. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `refused: <code>` and exit 2 | The operation refused the call, for example a robots, policy or scope refusal | Read the code, change the request or the caller's scopes, and rerun; do not fetch the page by another route. |
| `set ARBORA_URL and ARBORA_TOKEN` | The endpoint or token is missing from the environment | Export both values for the run and rerun the command. |
| `give --query or --urls` | The call named neither a query nor a URL | Pass a `--query` or one or more `--urls`. |
| Output directory has no files | The Document has no enriched chunks yet | Rerun after the operation reports the Document as enriched. |
