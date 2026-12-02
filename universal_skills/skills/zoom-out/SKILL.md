---
name: zoom-out
domain: system
skill_type: skill
description: >-
  Tell the agent to zoom out and give broader context or a higher-level
  perspective. Use when you're unfamiliar with a section of code or need to
  understand how it fits into the bigger picture.
license: MIT
tags: [zoom out, meta, overview, context]
metadata:
  spec_digest: 'acaaae43c3b9bf4e57b775a1b93df7e76f9e98afd09fed47c903c46c590a9941'
  version: '1.7.0'
  author: Knuckles-Team
---

I don't know this area of code well. Go up a layer of abstraction. Give me a map of all the relevant modules and callers, using the project's domain glossary vocabulary.

## Steps

1. Identify the area in question with `grep -rn "<symbol or file name>" .`. Verify that the output lists the definition and its call sites.
2. List the modules around it with `ls <directory of the area>`. Verify that the neighbouring modules are named in your map.
3. Find the callers one layer up with `grep -rn "import <module>" .` (or the language's equivalent). Verify that each caller you report appears in the output.
4. Write the map using the project's domain glossary vocabulary, checking terms with `grep -rn -i "<term>" CONTEXT.md docs/`. Verify that every term used exists in the glossary or is flagged as missing.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| No call sites found | The symbol is used through a re-export or dynamic dispatch | Search for the re-exporting module name and for string references with `grep -rn "<name>" --include=*.py --include=*.ts .`. |
| No domain glossary exists | The project has no `CONTEXT.md` or glossary file | Say so in the map and use the names found in the code, rather than inventing vocabulary. |
| Map is too detailed | The agent stayed at the file level | Go up one more layer: group modules by responsibility and drop internal helpers from the map. |

<!-- spec:begin -->
## Goal

Give broader context and higher-level code perspective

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
4. Complete step 1 of skill-workflow-builder
   - Run: `mcp_tool`
   - Verify: Step 1 completes successfully
5. Complete step 2 of skill-workflow-builder
   - Run: `mcp_tool`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - DAG has cycle: fix dependencies and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - DAG has cycle: fix dependencies and retry. |
<!-- spec:end -->
