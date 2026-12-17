---
name: prompt-builder
description: >-
  Author and validate canonical system-prompt JSON blueprints for meristem agents and agent-packages. Use when creating or fixing a main_agent.json / a prompts directory JSON system prompt, when an agent-package needs its system prompt, or when a prompt must conform to the StructuredPrompt canonical schema. Do NOT use for content-generation templates or for authoring skills (use skill-builder).
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '8e36af375cc34e35c687e71603a6becf11ea5b4820a075a5967df53dd2f949ec'
  author: Knuckles-Team
  domain: agent-tools
  skill_type: skill
  tags: [prompts, system-prompt, agent, builder, structured-prompt, json]
---

# Prompt Builder

Scope: Author and validate canonical system-prompt JSON blueprints for meristem agents and agent-packages. Use when creating or fixing a main_agent.json / a prompts directory JSON system prompt, when an agent-package needs its system prompt, or when a prompt must conform to the StructuredPrompt canonical schema. Produces schema-valid blueprints with the body in instructions.core_directive plus schema_version/source/skills/tools, and validates them against the one shared validator (validate_canonical). Do NOT use for content-generation templates or for authoring skills (use skill-builder).

Authors and validates **canonical system-prompt JSON blueprints** — the
`StructuredPrompt` format (CONCEPT:MERISTEM-ORCH.routing.resolve-body-single-canonical) that meristem ingests into
the Knowledge Graph prompt library and that every agent-package ships as its
`prompts/main_agent.json`.

The canonical schema is **owned by the Pydantic model**
`meristem.prompting.structured.StructuredPrompt` — this skill is a thin,
drift-free front-end over it. The machine-readable JSON Schema is generated at
`meristem/prompting/prompt.schema.json` (via `scripts/gen_prompt_schema.py`).

## The canonical contract (what a valid prompt MUST have)

- `schema_version` — `"1.0"` (the canonical schema version).
- `task` — a stable slug/identifier (e.g. `"gitlab-agent"`).
- `type` — must be `"prompt"`.
- `source` — provenance / KG namespace (e.g. `"gitlab-api"` or `"meristem:base"`).
- **Body** in `instructions.core_directive` (the ONE canonical body location).
  Legacy top-level `content`/`input` are migration-only — never author them.

Optional but standardized: `metadata` (description/topic/tone/style/audience),
`identity` (role/goal/personality), the rest of `instructions`
(responsibilities/capabilities/workflow/quality_checklist), `engineering_rules`,
`rules`, `skills` (skill slugs the prompt expects installed), `tools`, and the
composition fields `extends` (e.g. `"meristem:base"`) + `compose`
(`append` | `prepend` | `replace`).

## Build a prompt

```bash
python scripts/build_prompt.py \
  --task gitlab-agent --source gitlab-api \
  --role "GitLab Platform Engineer" \
  --directive "You are the GitLab agent. Use the gitlab MCP tools to manage projects, MRs, and pipelines. Verify before mutating." \
  --skills gitlab-mr-publisher --tools workspace-manager,agent-workflows \
  --extends meristem:base \
  -o /path/to/pkg/prompts/main_agent.json
```

Or scaffold a placeholder skeleton to fill in: `python scripts/build_prompt.py
--task my-agent --source my-pkg --scaffold -o prompts/main_agent.json`.

## Validate a prompt

```bash
python scripts/validate_prompt.py prompts/main_agent.json
```

The validator fails on any non-canonical field. It is the same
`validate_canonical` used by the CI gate (`check_prompt_schema.py`) and
per-package `test_prompt_parity.py`, so "valid here" means "valid in CI".

<!-- spec:begin -->
## Goal

Author and validate canonical system-prompt JSON blueprints for meristem agents and agent-packages.

## Steps

1. Choose the `task` slug, `source` namespace, role and directive for the agent.
   - Run: `task`
   - Verify: `ls scripts/` shows `build_prompt.py` and `validate_prompt.py`.
2. Generate the blueprint with `python scripts/build_prompt.py --task <slug> --source <source> --directive "<text>" -o prompts/main_agent.json`.
   - Run: `python scripts/build_prompt.py --task <slug> --source <source> --directive "<text>" -o prompts/main_agent.json`
   - Verify: The output file exists and holds `instructions.core_directive`.
3. Validate it with `python scripts/validate_prompt.py prompts/main_agent.json`.
   - Run: `python scripts/validate_prompt.py prompts/main_agent.json`
   - Verify: The validator exits with status 0.
4. Check the contract fields with `grep -n '"schema_version"\|"type"' prompts/main_agent.json`.
   - Run: `grep -n '"schema_version"\|"type"' prompts/main_agent.json`
   - Verify: `schema_version` is `1.0` and `type` is `prompt`.

## Outputs

- `schema_version` is `1.0` and `type` is `prompt`.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `ls scripts/` shows `build_prompt.py` and `validate_prompt.py` | Stop, read the output of `task`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: The output file exists and holds `instructions.core_directive` | Stop, read the output of `python scripts/build_prompt.py --task <slug> --source <source> --directive "<text>" -o prompts/main_agent.json`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: The validator exits with status 0 | Stop, read the output of `python scripts/validate_prompt.py prompts/main_agent.json`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `schema_version` is `1.0` and `type` is `prompt` | Stop, read the output of `grep -n '"schema_version"\|"type"' prompts/main_agent.json`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| ImportError for `meristem` | The package is not installed | Run `pip install meristem` and rerun the script |
| Validator rejects top-level `content` or `input` | Legacy fields were authored | Move the body into `instructions.core_directive` and delete the legacy fields |
| Placeholder text remains after `--scaffold` | Skeleton was not filled in | Replace every placeholder value and revalidate |

## Notes

- Both scripts guard the `meristem` import and print an install hint if
  it is missing (`pip install meristem`).
- A package contributes its prompt to the KG library by declaring a
  `[project.entry-points."scion_sdk.connector"]` entry point and
  placing it in the package's `prompts/` directory (the `connector-builder` skill of scion-sdk generates it).
- For per-agent overrides without editing the package, drop a `*.json` into the
  XDG overlay `~/.config/arbora/prompts/`.
