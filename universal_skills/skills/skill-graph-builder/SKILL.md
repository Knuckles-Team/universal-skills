---
name: skill-graph-builder
domain: agent-tools
skill_type: skill
description: >-
  Turn a documentation source (site, PDF, directory, URL, REST/DB/MCP connector, generated text, or KG subgraph) into a standardized skill-graph: SKILL.md, references, index.json, optional OVERVIEW.md, sources.json, with refresh, restyle and rebuild loops. Use to capture a reference manual as a reusable skill. Do NOT use to hand-write a single skill (skill-builder).
license: MIT
tags: [skill-graph, builder, automation, docs, skill, generator, transformation]
metadata:
  spec_digest: 'f8592dc6ac30e43a72a182f543e248561cf3a4228d71a26f6460a43abb27fc36'
  version: '1.7.0'
  author: Knuckles-Team
---
# Skill-Graph-Builder (Any Source → Standardized Skill-Graph)

Scope: Transform any documentation source — a website, a PDF/Office file, a local directory, a single URL, a REST/DB/MCP connector, freshly generated text, or a Knowledge-Graph subgraph — into a polished, standardized agent skill-graph (SKILL.md + reference/ manual + machine-readable index.json + optional LLM-distilled OVERVIEW.md) with a sources.json provenance/freshness manifest, hybrid Knowledge-Graph + ontology enrichment, and keep-updated refresh/restyle/rebuild loops. The recipe to capture an entire reference manual as a reusable skill and create more.

A skill-graph is an externally-consumable corpus of knowledge packaged as an agent
skill: a `SKILL.md` index over a `reference/` markdown tree. This builder is the
**single, unified way** to create one from any source. It is a thin front-end over
the meristem core pipeline
(`meristem.knowledge_graph.distillation.skill_graph_pipeline`), so every
skill-graph — no matter the source — comes out in the same shape with the same
provenance + freshness tracking.

## What makes it unified

* **Any source kind** → one normalized `reference/` markdown tree:
  `web`, `pdf`, `office`, `dir`, `url_reader`, `rest`, `database`, `mcp_tool`,
  `generated` (LLM-authored), `kg_query` (distilled from the Knowledge Graph).
* **Polished, standardized output** — every graph ships:
  * a polished `SKILL.md` (badge table, a "🧭 How to use this skill-graph" agent-guidance
    block, TOC with per-folder counts) over a `reference/` markdown tree;
  * `sources.json` — provenance/freshness manifest (per source kind/uri/options,
    content-hash, fetch time + per-file integrity fingerprints);
  * `index.json` — a machine-readable navigation map (per-file path/title/group/bytes/
    headings/url) for programmatic jump-to. Reference files are stored FLAT and
    portable: `reference/<hash>.md` where `hash` is a short SHA-1 of the section's
    source URL (falling back to its title), not a nested title-derived path — so
    generated trees stay short and Windows/macOS-safe (no MAX_PATH, illegal-char, or
    case-collision risk). The human `title`/`group`/`url` live in the matching
    `index.json` section entry, not the filename.
  * optionally `OVERVIEW.md` — an **LLM-distilled essence + cheatsheet** (`--distill`),
    so the agent reads the distilled knowledge first and drills into `reference/` only
    for detail (three tiers: map → essence → full manual).
* **Content-optimized**: whitespace-normalized, exact-duplicate pages dropped (crawls
  emit the same page under many URLs) — denser signal, fewer wasted tokens.
* **Hybrid-auto KG + ontology synergy**: the offline corpus is always produced;
  when the graph daemon is reachable the corpus is **also** ingested into the
  Knowledge Graph (Document/Chunk/Concept nodes + the `SkillGraph` ontology interface),
  and the SKILL.md then tells the agent to `graph_search` the graph's domain for
  cross-cutting questions. Degrades cleanly to offline-only when the daemon is down.
* **Freshness + keep-updated**: `status` reports staleness; `refresh` re-downloads and
  re-ingests **only changed corpora** (delta); `restyle` re-renders presentation with
  no re-crawl; `rebuild` re-acquires and bumps the version.

## Create a skill-graph (CLI)

```bash
# Website (recursive crawl via this repo's crawl4ai web-crawler)
python scripts/generate_skill.py https://example.com/docs my-skill --max-depth 2

# Multiple URLs (comma-separated) — merged into one graph
python scripts/generate_skill.py "https://docs.site.com,https://api.site.com" my-skill

# A PDF (e.g. ServiceNow docs) — local path or URL
python scripts/generate_skill.py https://example.com/manual.pdf servicenow --max-file-kb 50

# A local directory of markdown / documents
python scripts/generate_skill.py ./docs my-skill --description "..."

# Distil FROM the Knowledge Graph (seed node id or natural-language query)
python scripts/generate_skill.py "" servicenow --from-kg "servicenow incident management"

# Build AND distill an OVERVIEW.md (essence + cheatsheet) in one shot
python scripts/generate_skill.py https://example.com/docs my-skill --distill

# Offline only (skip the hybrid-auto KG ingestion)
python scripts/generate_skill.py https://example.com/docs my-skill --no-kg
```

Common flags: `--max-depth`, `--max-pages`, `--max-file-kb` (split threshold),
`--disable-magic-js`, `--wait-for`, `--target-type {skills,skill-graphs}`,
`--output-dir`, `--description`, `--no-kg`, `--from-kg`, `--distill`.

> Naming: a `-docs` suffix is enforced (e.g. `my-skill` → `my-skill-docs`). The graph
> is written to the in-workspace `skill-graphs` repo when present, else a local cache,
> unless `--output-dir` is given.

## The full toolbox (the recipe to create + maintain more)

All verbs are subcommands of the core pipeline module
(`python -m meristem.knowledge_graph.distillation.skill_graph_pipeline …`); the
builder CLI above is a thin front-end over `build`:

| Verb | Does |
|------|------|
| `build` | acquire any source(s) → standardized graph (+ index.json, hybrid KG) |
| `distill --dir\|--root` | LLM-distill an `OVERVIEW.md` essence/cheatsheet tier |
| `restyle --dir\|--root` | re-render SKILL.md + index.json from existing content (no re-crawl) |
| `status --dir [--quick]` | report whether a graph is stale vs its sources |
| `refresh --dir\|--root [--force]` | re-download + re-ingest **only changed** corpora (delta); cron-friendly |
| `rebuild --dir` | re-acquire from recorded sources, bump version |
| `migrate --dir\|--root [--apply]` | bring a legacy graph onto the contract (reacquire/wrap) |
| `plan --root` | classify every graph for migration |

```bash
# keep a whole library updated (delta re-ingest) — schedule via cron
python -m ...skill_graph_pipeline refresh --root /path/to/skill_graphs

# roll a presentation/renderer upgrade across every graph (cheap, offline)
python -m ...skill_graph_pipeline restyle --root /path/to/skill_graphs
```

### Crawl engine (crawl4ai) setup

`web`/`reacquire`/`refresh` re-crawl with the real JS-rendering **crawl4ai** when
available, else a basic connector. crawl4ai runs in its own interpreter so it can live
in a dedicated venv:

```bash
export SKILL_GRAPH_CRAWLER_PYTHON=/path/to/crawler-venv/bin/python  # has crawl4ai
export SKILL_GRAPH_CRAWLER=<this-repo>/research/web-crawler/scripts/crawl.py
export SKILL_GRAPH_CRAWL_TIMEOUT=900   # per-site bound; SKILL_GRAPH_MAX_PAGES caps pages
```

(See `meristem/docs/guides/skill-graph-migration.md` for the full crawl4ai +
Chrome install + the migration/refresh runbook.)

## Steps

1. Pick the source kind and output name, and confirm the builder CLI exists with `python scripts/generate_skill.py --help`. Verify that the help text lists `--max-depth`, `--distill`, `--from-kg` and `--no-kg`.
2. Build the graph with `python scripts/generate_skill.py https://example.com/docs my-skill --max-depth 2 --distill`, substituting the real source. Verify that the command prints the output directory and that it contains `SKILL.md`, `index.json` and `sources.json`.
3. Check the corpus layout with `ls <output-dir>/reference | head`. Verify that files are flat `<hash>.md` names and that `OVERVIEW.md` exists when `--distill` was passed.
4. Report staleness with `python -m meristem.knowledge_graph.distillation.skill_graph_pipeline status --dir <output-dir> --quick`. Verify that the report names the graph and marks each source fresh or stale.
5. Keep it current with `python -m meristem.knowledge_graph.distillation.skill_graph_pipeline refresh --dir <output-dir>`. Verify that only changed corpora are re-ingested and that `sources.json` shows a new fetch time for them.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Crawl returns zero pages | crawl4ai interpreter not configured, so the basic connector ran | Set `SKILL_GRAPH_CRAWLER_PYTHON` to a venv that has crawl4ai, export `SKILL_GRAPH_CRAWLER`, and rebuild with `--max-depth 2` |
| Output directory name differs from the one requested | The `-docs` suffix is enforced | Use the suffixed name (`my-skill-docs`) in later `status`/`refresh` calls, or pass `--output-dir` |
| Build finishes but no KG nodes appear | arbora daemon unreachable, so the build degraded to offline | Start arbora and run `refresh --dir <output-dir> --force`, or accept offline-only and pass `--no-kg` to silence it |
| `refresh` reports nothing changed after a restyle need | Presentation changes do not alter source hashes | Run `restyle --dir <output-dir>` instead of `refresh` |

## Via the Knowledge-Graph MCP surface

If arbora is reachable, drive the same pipeline through `graph_ingest`:

* `action=build_skill_graph` — `corpus_name`=name, `target_path`=output parent dir,
  `base_path`=JSON list of sources `[{"kind","uri","options"}]` or `kind=uri,...`
  shorthand, `description`=optional.
* `action=skill_graph_status` — `target_path`=dir (`corpus_name=quick` to skip network).
* `action=rebuild_skill_graph` — `target_path`=dir.

## How it works

1. **Acquire**: each source is routed to the right extractor — this repo's crawl4ai
   web-crawler for `web`, `markitdown`/`pymupdf4llm` for documents, the meristem
   source-connector registry for `rest`/`database`/`mcp_tool`/`url_reader`, an LLM for
   `generated`, and the KG distiller for `kg_query` — all normalized to markdown.
2. **Standardize**: large files are split (`mdsplit` + line fallback); a hierarchical
   TOC is built; the standardized `SKILL.md` + `sources.json` are written and validated.
3. **Enrich (hybrid-auto)**: when reachable, the corpus is ingested into the KG and
   linked to the `SkillGraph` ontology interface; a `kg_manifest.json` round-trips a
   `kg_query` graph back into another KG.

## OKF conformance (Open Knowledge Format)

Every skill-graph this builder produces is a valid **OKF bundle** (Google Cloud Open
Knowledge Format): each `reference/*.md` carries YAML frontmatter with a required
`type` (+ title/description/resource/timestamp), each directory gets an `index.md`
(progressive disclosure), and the root gets a `log.md` (history) — alongside the machine
`index.json`/`sources.json` twins. This is emitted automatically by
`skill_graph_pipeline` (`distillation/okf_bundle.py`). The meristem concept
skill-graph additionally stamps each file with its OKF-CIS `id:`, making it the canonical
concept bundle. See meristem `docs/okf-cis.md`.

<!-- spec:begin -->
## Goal

The builder distills any source into a skill graph

## Steps

1. Initialize skill-graph-builder
   - Run: `skill-graph-builder.setup`
   - Verify: All inputs available
2. Execute skill-graph-builder
   - Run: `skill-graph-builder.execute`
   - Verify: Output produced
3. Verify skill-graph-builder results
   - Run: `skill-graph-builder.verify`
   - Verify: Success criteria met

## Outputs

- 001
- 002
- 003
- 004

## Tool actions

Required:
- `graph_search`
- `mcp_tool`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
<!-- spec:end -->
