---
name: zoom-out
description: >-
  Tell the agent to zoom out and give broader context or a higher-level
  perspective. Use when you're unfamiliar with a section of code or need to
  understand how it fits into the bigger picture.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'd94424f7cc9ebfdf8c33da35e9599ca9e3d439ef313badc040206d742e5e26f4'
  version: '1.9.0'
  author: Knuckles-Team
  domain: system
  skill_type: skill
  tags: [zoom out, meta, overview, context]
---

I don't know this area of code well. Go up a layer of abstraction. Give me a map of all the relevant modules and callers, using the project's domain glossary vocabulary.

<!-- spec:begin -->
## Goal

Tell the agent to zoom out and give broader context or a higher-level perspective.

## Steps

1. Identify the area in question with `grep -rn "<symbol or file name>" .`.
   - Run: `grep -rn "<symbol or file name>" .`
   - Verify: The output lists the definition and its call sites.
2. List the modules around it with `ls <directory of the area>`.
   - Run: `ls <directory of the area>`
   - Verify: The neighbouring modules are named in your map.
3. Find the callers one layer up with `grep -rn "import <module>" .` (or the language's equivalent).
   - Run: `grep -rn "import <module>" .`
   - Verify: Each caller you report appears in the output.
4. Write the map using the project's domain glossary vocabulary, checking terms with `grep -rn -i "<term>" CONTEXT.md docs/`.
   - Run: `grep -rn -i "<term>" CONTEXT.md docs/`
   - Verify: Every term used exists in the glossary or is flagged as missing.

## Outputs

- Every term used exists in the glossary or is flagged as missing.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The output lists the definition and its call sites | Search for the re-exporting module name and for string references with `grep -rn "<name>" --include=*.py --include=*.ts .`. |
| Step 2 fails | The check did not hold: The neighbouring modules are named in your map | Stop, read the output of `ls <directory of the area>`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: Each caller you report appears in the output | Stop, read the output of `grep -rn "import <module>" .`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: Every term used exists in the glossary or is flagged as missing | Say so in the map and use the names found in the code, rather than inventing vocabulary. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| No call sites found | The symbol is used through a re-export or dynamic dispatch | Search for the re-exporting module name and for string references with `grep -rn "<name>" --include=*.py --include=*.ts .`. |
| No domain glossary exists | The project has no `CONTEXT.md` or glossary file | Say so in the map and use the names found in the code, rather than inventing vocabulary. |
| Map is too detailed | The agent stayed at the file level | Go up one more layer: group modules by responsibility and drop internal helpers from the map. |
