---
name: skill-graph-builder
description: >-
  Turn a documentation source (a site, a PDF or Office file, or a local directory of markdown) into a standard skill graph: SKILL.md, a flat reference corpus, index.json and sources.json. Use to capture a reference manual as a reusable skill graph. Do NOT use to hand-write a single skill (skill-builder).
license: MIT
metadata:
  spec_digest: 'e2f38ffc2e0f3dae534c7c38d79465d6dbac37fb9de8b156a97fb51599f65d57'
  version: '1.7.4'
  author: Knuckles-Team
  domain: agent-tools
  skill_type: skill
  tags: [skill-graph, builder, docs, generator]
---
# Skill-Graph-Builder

A skill graph is a corpus of knowledge packaged as a skill: a `SKILL.md` index
over a flat `reference/` folder of markdown files, with an `index.json` map and
a `sources.json` provenance record. This builder is the one producer of the
graphs in the `skill-graphs` collection. The pipeline it runs lives in this
repository (`universal_skills/skill_graph_pipeline/`) and depends on no retired
package.

## Create a graph

```bash
# A documentation site, fetched by the web-crawler skill through research.web
python scripts/generate_skill.py https://example.com/docs my-skill --max-pages 50

# A PDF or Office file, and a local directory of markdown
python scripts/generate_skill.py ./manual.pdf my-skill
python scripts/generate_skill.py ./docs my-skill --description "Reference for my-skill"

# Also write the concept layer as an ontology module
python scripts/generate_skill.py ./docs my-skill --concepts

# Distill one engine subgraph: node ids in, a graph directory with an
# export-manifest.json whose typed properties round-trip out
python scripts/generate_skill.py --graph-name research-docs --node-ids claim-1,claim-2
```

Flags: `--max-depth` (recorded with a web source), `--max-pages`, `--max-file-kb`
(split threshold), `--target-type {skills,skill-graphs}`, `--output-dir`,
`--description`, `--node-ids`, `--concepts` and `--graph-name`.

A positional name that does not end in `-docs` gets that suffix. Pass
`--graph-name <name>` to use an exact name with no suffix; it replaces the
positional name. The graph is written to
`skill_graphs/skills` of the sibling `skill-graphs` checkout when it exists,
otherwise to a local cache, unless `--output-dir` is given.

## What a graph holds

* `reference/<hash>.md`: one flat file per page, named by a short SHA-256 of its
  source URL or title (12 then 16 characters on a collision). Files above
  `--max-file-kb` are split at second-level headings.
* `index.json`: path, title, group, size and headings of every file.
* `sources.json`: schema `skill-graph-sources/v1`, `builder_version`,
  `built_at`, one record per source (`kind`, `uri`, `options`, `extractor`,
  `fetched_at`, `content_hash`, `doc_count`) and a SHA-256 per file.
* `SKILL.md`: flat frontmatter with `skill_type: graph`, and a table of contents.
* With `--concepts`: `ontology/<graph>.ttl`, one class per concept, each
  `rdfs:subClassOf` a class of the engine core, with no `owl:imports`.

The builder writes the offline corpus; `distill` reads one engine subgraph back
into a graph directory whose `export-manifest.json` carries the typed
properties verbatim. The engine imports a finished graph as a pack.

## Keep a graph current

The pipeline verbs are `build`, `distill`, `restyle`, `status`, `refresh` and
`rebuild`. `distill` exports one engine subgraph (`eg.graph.GetSubgraph`) as a
graph directory plus `export-manifest.json`; a node whose properties are not
JSON-serializable refuses the export and names the node. `status` compares the
record with the files and with a fresh read of each source. `refresh` rebuilds
only when a source changed. `restyle` re-renders `SKILL.md` and `index.json`
without re-acquiring. `rebuild` re-reads the recorded sources and bumps the
patch version.

```python
from pathlib import Path
from universal_skills.skill_graph_pipeline import SkillGraphPipeline

pipe = SkillGraphPipeline()
print(pipe.status(Path("my-skill-docs")))
```

<!-- spec:begin -->
## Goal

Turn a documentation source (a site, a PDF or Office file, or a local directory of markdown) into a standard skill graph: SKILL.md, a flat reference corpus, index.json and sources.json.

## Steps

1. Pick the source and the output name, and confirm the CLI exists with `python scripts/generate_skill.py --help`.
   - Run: `python scripts/generate_skill.py --help`
   - Verify: The help text lists `--max-pages`, `--node-ids` and `--concepts`.
2. Build the graph with `python scripts/generate_skill.py ./docs my-skill --output-dir out`, substituting the real source.
   - Run: `python scripts/generate_skill.py ./docs my-skill --output-dir out`
   - Verify: The command prints the file count and that `out/my-skill-docs` holds `SKILL.md`, `index.json` and `sources.json`.
3. Check the corpus layout with `ls out/my-skill-docs/reference | head`.
   - Run: `ls out/my-skill-docs/reference | head`
   - Verify: Every entry is a flat `<hash>.md` name with no sub-folder.
4. Check freshness with `python -c "from pathlib import Path; from universal_skills.skill_graph_pipeline import SkillGraphPipeline as P; print(P().status(Path('out/my-skill-docs')))"`.
   - Run: `python -c "from pathlib import Path; from universal_skills.skill_graph_pipeline import SkillGraphPipeline as P; print(P().status(Path('out/my-skill-docs')))"`
   - Verify: The report names the graph and shows `state` as `current`.

## Outputs

- The report names the graph and shows `state` as `current`.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The help text lists `--max-pages`, `--node-ids` and `--concepts` | Use the suffixed name in later calls, or pass `--graph-name <name>` to keep an exact name. |
| Step 2 fails | The check did not hold: The command prints the file count and that `out/my-skill-docs` holds `SKILL.md`, `index.json` and `sources.json` | Use the suffixed name in later calls, or pass `--graph-name <name>` to keep an exact name. |
| Step 3 fails | The check did not hold: Every entry is a flat `<hash>.md` name with no sub-folder | Use the suffixed name in later calls, or pass `--graph-name <name>` to keep an exact name. |
| Step 4 fails | The check did not hold: The report names the graph and shows `state` as `current` | Use the suffixed name in later calls, or pass `--graph-name <name>` to keep an exact name. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Crawl returns zero pages | The `research.web` call returned no Documents, or `ARBORA_URL` and `ARBORA_TOKEN` are unset | Set both variables, check the refusal code the web-crawler skill prints, and rebuild. |
| The distill refuses a node | The node's properties are not JSON-serializable | The refusal names the node; drop the unserializable property or fix the node, then distill again. |
| The distill cannot reach the engine | `ARBORA_URL` or `ARBORA_TOKEN` is unset, or the arbora client is missing | Set both variables in a served environment, or pass the pipeline a `subgraph_fn`. |
| `unrecognized arguments: --no-kg` | A retired flag was passed (`--no-kg`, `--ingest-kg`, `--append`, `--from-kg`) | Drop it; the builder writes the offline corpus only. |
| Output directory name differs from the one requested | The `-docs` suffix is enforced on a positional name | Use the suffixed name in later calls, or pass `--graph-name <name>` for an exact name. |
| `download the document first` | A PDF or Office source was given as a URL | Download the file and pass its local path. |
