---
name: universal-installer
description: >-
  Install and wire the fleet contribution surface into an agent tool in one step: skills, skill-graphs, workflows, ontologies, prompts, plus MCP config for arbora. Use when you need to install skills or ontologies into Claude Code, Windsurf, OpenCode, Codex, Cursor, or a custom path. Do NOT use to create skill content (skill-builder, skill-workflow-builder, skill-graph-builder).
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'ff3de436936c34da48af2004fdf7f757d392698117db97ca88f84e9ad1e3ca16'
  version: '1.9.0'
  author: Knuckles-Team
  supersedes: skill-installer
  domain: core
  skill_type: skill
  tags: [skills, ontologies, prompts, mcp, installer, deployment, agent-tools]
---
# Universal Installer Skill

Scope: Install and wire the whole fleet contribution surface into an agent tool in one step: skills, skill-graphs, skill-workflows, ontologies, and system prompts — plus generating/patching supported JSON-client MCP configuration to wire arbora (portable local stdio, or a remote instance) and auto-detected agents MCP server. Supports installing from pip-installed providers or directly from an agents project checkout. Use when the user wants to install skills or ontologies or prompts into Windsurf, Claude Code, OpenCode, Antigravity, Codex, Devin, Cursor, or a custom agent path, or wants an agent tool wired up end-to-end (skills + MCP servers) in one command. Do NOT use for creating or editing skill/ontology/prompt content — use skill-builder / skill-workflow-builder / skill-graph-builder for that.

The successor to `skill-installer`. Installs the **whole fleet contribution surface**
into agent-tool directories by **copy** (default) or **symlink** (`--symlink`), in
one entry point per artifact type:

- **Skills, skill-graphs, skill-workflows** — into each target tool's skill directory
  (unchanged behavior from `skill-installer`; every capability below is additive).
- **Ontologies + system prompts** — the other two legs of the
  `scion_sdk.connector` convention (`prompts/` and `ontology/` under the package), materialized into the canonical
  Arbora XDG tree (`$XDG_DATA_HOME/arbora/{prompts,ontologies}/<provider>/…`)
  so the KG/medulla side can ingest them — see "Ontology & prompt
  installation" below.
- **arbora + fleet MCP wiring** — generates/patches supported JSON clients
  with a portable installed `arbora` stdio entry (or a remote URL), plus one
  entry per auto-detected `agents/*` MCP server — see
  "MCP server wiring" below.
- **Per-package auto-detection**, including installing directly from an
  `agents/*` project checkout that isn't pip-installed yet (`--from-package`).

> **Prefer `--symlink`** for skills/skill-graphs (unchanged from `skill-installer`):
> links each skill to the installed package instead of copying, so there are no
> duplicate files on disk and every skill auto-updates on `pip install -U`.
> Ontologies and prompts are always **copied** (they are consumed as data by
> meristem/medulla, not executed in place).

> **Refactor-safe (symlink mode).** A `--symlink` install repoints a moved skill's
> stale link to its new source and prunes broken links left by a renamed/removed
> skill on a full install (`--no-prune` to disable) — unchanged from `skill-installer`.

<!-- spec:begin -->
## Goal

Install and wire the fleet contribution surface into an agent tool in one step: skills, skill-graphs, workflows, ontologies, prompts, plus MCP config for arbora.

## Steps

1. Install the providers with `pip install universal-skills skill-graphs`.
   - Run: `pip install universal-skills skill-graphs`
   - Verify: `pip show universal-skills` prints a version and `install-universal --help` lists `--tool`, `--symlink` and `--arbora`.
2. Install skills, ontologies and prompts into the target tool with `install-universal --tool claude --symlink --layer atomic --arbora stdio`.
   - Run: `install-universal --tool claude --symlink --layer atomic --arbora stdio`
   - Verify: `ls -l ~/.claude/skills | head` shows symlinks into the installed package.
3. Confirm the ontology and prompt legs landed with `ls "${XDG_DATA_HOME:-$HOME/.local/share}/arbora/ontologies" "${XDG_DATA_HOME:-$HOME/.local/share}/arbora/prompts"`.
   - Run: `ls "${XDG_DATA_HOME:-$HOME/.local/share}/arbora/ontologies" "${XDG_DATA_HOME:-$HOME/.local/share}/arbora/prompts"`
   - Verify: Each lists one folder per provider.
4. Check the MCP wiring with `grep -n '"arbora"' ~/.claude.json`.
   - Run: `grep -n '"arbora"' ~/.claude.json`
   - Verify: The entry shows `"command": "arbora"` with `--transport stdio`, or the remote `"url"` you passed with `--arbora-url`.
5. Check the manifest with `python3 -m json.tool "${XDG_DATA_HOME:-$HOME/.local/share}/arbora/install-manifest.json"`.
   - Run: `python3 -m json.tool "${XDG_DATA_HOME:-$HOME/.local/share}/arbora/install-manifest.json"`
   - Verify: Each provider lists the artifact types and counts installed this run, and follow the printed `source_sync` hint.

## Outputs

- Each provider lists the artifact types and counts installed this run, and follow the printed `source_sync` hint.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `pip show universal-skills` prints a version and `install-universal --help` lists `--tool`, `--symlink` and `--arbora` | Run `pip install universal-skills`, or call `python scripts/install.py` from a checkout. |
| Step 2 fails | The check did not hold: `ls -l ~/.claude/skills | head` shows symlinks into the installed package | Run `pip install universal-skills`, or call `python scripts/install.py` from a checkout. |
| Step 3 fails | The check did not hold: Each lists one folder per provider | Install from the checkout with `install-universal --tool claude --from-package <path-to-agents-package>`. |
| Step 4 fails | The check did not hold: The entry shows `"command": "arbora"` with `--transport stdio`, or the remote `"url"` you passed with `--arbora-url` | Rerun with `--arbora remote --arbora-url https://arbora.example.com/mcp`. |
| Step 5 fails | The check did not hold: Each provider lists the artifact types and counts installed this run, and follow the printed `source_sync` hint | Move the change into `universal_skills/overlays/<skill>/` and run `python scripts/sync_upstream_skills.py --update <source-id>` again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `install-universal: command not found` | The package is not installed in the active environment | Run `pip install universal-skills`, or call `python scripts/install.py` from a checkout. |
| No ontologies or prompts installed for a connector | The connector is not pip-installed, so entry-point discovery misses it | Install from the checkout with `install-universal --tool claude --from-package <path-to-agents-package>`. |
| `--arbora remote` is rejected | `--arbora-url` was not supplied | Rerun with `--arbora remote --arbora-url https://arbora.example.com/mcp`. |
| An existing MCP entry was not changed | Merges never overwrite without `--force` | Review the entry in the client config and rerun with `--force` only if replacing it is intended; the target file is backed up first. |
| `--check --verify-pin` fails on upstream skills | A vendored file was edited by hand | Move the change into `universal_skills/overlays/<skill>/` and run `python scripts/sync_upstream_skills.py --update <source-id>` again. |

## Supported Tools

OS-aware; kept in parity across the skill-directory leg and the MCP-config leg so one
bootstrap wires both.

**Skill/skill-graph directories** (`--tool`):
- **Claude Code**: `~/.claude/skills/`
- **Windsurf**: `~/.codeium/windsurf/skills/`
- **OpenCode**: `~/.config/opencode/skills/`
- **OpenClaw**: `~/.openclaw/skills/`
- **Antigravity**: `~/.gemini/antigravity/skills/`
- **Codex**: `~/.codex/skills/`
- **Devin**: `~/.config/devin/skills/`
- **Cursor**: `~/.cursor/skills/`
- **Grok Code** (`grok` / `grok-code`): `~/.grok/skills/`
- **Zed**: `~/.config/zed/skills/`
- **arbora / agent-terminal-ui** (canonical XDG store): `$XDG_DATA_HOME/arbora/skills/`
  — always kept current on every global install (opt out with `--no-xdg`).

**MCP config files** (same `--tool` key, MCP-config leg): Claude Code (`~/.claude.json`),
Claude Desktop, Windsurf, OpenCode, Antigravity, Devin, Codex, Cursor
(`~/.cursor/mcp.json`), and arbora/agent-terminal-ui — the full set the bundled
`mcp-installer` supports (extended with **Cursor**, previously skill-only-parity).
`merge`, never overwrite, unless `--force`.

**Per-agent frontmatter adaptation (Codex)** — unchanged from `skill-installer`:
canonical `SKILL.md` stays Claude-native; installing into Codex's flat-discovery,
restricted-frontmatter `~/.codex/skills` demotes non-Codex keys into `metadata`,
sanitizes `description`, forces a copy (never symlink), and promotes nested
sub-skills + skill-graphs to the target's top level. Full contract table in
`STANDARDS.md` §5. (The old `skill-installer` → `universal-skill-installer`
Codex name-collision rename is gone — the skill itself is no longer named
`skill-installer`, so the collision with Codex's own built-in no longer applies.)

## Tools

### install_skills (skills / skill-graphs / skill-workflows)

Unchanged interface from `skill-installer` — see full flag reference below. Both
`universal-skills` and `skill-graphs` should be pip-installed first:
```bash
pip install universal-skills
pip install skill-graphs
```

#### Arguments
- `--tool`: Target tool (claude, claude-desktop, windsurf, opencode, openclaw,
  antigravity, codex, devin, cursor, grok, zed, arbora,
  agent-terminal-ui, or a custom path).
- `--all-detected` / `--all`: Install into every detected / every known tool.
- `--interactive` / `-i`: Interactively pick target tools, source providers, AND
  the arbora MCP wiring mode (new — see below). Auto-enabled on a bare
  TTY-attached invocation.
- `--providers`: Comma-separated skill/prompt/ontology providers to install from
  (`universal-skills` and/or installed connector names). Default: all.
- `--from-package <path>`: Install directly from an `agents/*` project checkout
  that is **not yet pip-installed** — parses its `pyproject.toml`
  `scion_sdk.connector` entry point and installs
  straight from the checkout's source tree. See "Per-package auto-detection".
- `--skills`, `--group`, `--force`, `--symlink`/`--link`, `--layer`,
  `--install-skill-graphs`, `--no-prune`, `--no-xdg`, `--validate`: unchanged
  from `skill-installer` (see below for the full description of each).
- `--no-ontologies` / `--no-prompts`: Skip the ontology / prompt install leg
  (both run by default — see below).
- `--arbora {stdio,remote,skip}`: How to wire arbora into the target's MCP
  config (default `stdio`; interactive picker asks if not given and a TTY is
  attached). See "MCP server wiring".
- `--arbora-url <url>`: Remote arbora URL, required when `--arbora remote`.
- `--no-mcp`: Skip MCP config wiring entirely (skills/ontologies/prompts only).

```bash
# RECOMMENDED for Claude: symlink the atomic layer, wire arbora + fleet MCP servers
install-universal --tool claude --symlink --layer atomic --arbora stdio

# Install everything into every detected tool (interactive picker if TTY-attached)
install-universal --all-detected --symlink

# Wire a remote arbora instead of the installed local stdio launcher
install-universal --tool claude --arbora remote --arbora-url https://arbora.example.com/mcp

# Install directly from an unreleased agents/* checkout (skills+prompts+ontology)
install-universal --tool claude --from-package ${MERISTEM_WORKSPACE_ROOT}/agent-packages/agents/gitlab-api
```

> Invoke via the `install-universal` console entry point (installed with the
> package). The legacy `install-skills` console entry (from `skill-installer`)
> still works and now points at this same implementation — no functionality lost.

## Ontology & prompt installation (new)

Content is found by convention under each connector package declared through the
`scion_sdk.connector` entry point (`installed_connectors()`, each
`ResolvedConnector.dirs`): `skills/`, `prompts/` and `ontology/`. This skill makes sure
the prompt and ontology legs are materialized into
`$XDG_DATA_HOME/arbora/{prompts,ontologies}/<connector>/…` as part of the SAME
install run a user already runs for skills. `scripts/providers.py` copies each connector's
`*.json` prompts and `*.ttl` (+ `shapes/*.ttl`) ontology files into that layout. It needs
`scion-sdk` and no meristem import.

Ontologies/prompts always land in the XDG tree (never in a per-tool skill
directory — Claude Code etc. don't consume `.ttl`/prompt JSON directly); only
the skills/skill-graphs leg is tool-specific. Skip with `--no-ontologies` /
`--no-prompts`.

## Per-package auto-detection (new)

When an `agents/*` package is **already pip-installed**, its skills/prompts/
ontologies are picked up automatically through the standard entry-point
discovery above — nothing new to invoke.

When it is **not yet installed** (a checkout you're developing against, e.g.
`agent-packages/agents/<pkg>`), pass `--from-package <path>`:
`scripts/from_package.py` reads that package's `pyproject.toml` directly
(stdlib `tomllib`, no network/pip needed) for its
`[project.entry-points."scion_sdk.connector"]` table, resolves the package
(`<pkg>` or `<pkg>:attr`) to a directory inside the checkout, and installs its
`skills/`, `prompts/` and `ontology/` through the same install paths as a normal
connector, named by the package's `[project].name`.

## MCP server wiring (new)

Reuses the bundled **`mcp-installer`** skill's config-merge machinery
(`merge_mcp_configs` / `install_mcp_config` — never overwrites unrelated
`mcpServers` entries, backs up the target file before merging) rather than
re-implementing it. `scripts/mcp_setup.py` builds two kinds of entries and
merges them into a supported JSON client's MCP config file. Codex remains a
skill-install target, but is intentionally skipped by this JSON leg. Register
Arbora in Codex through meristem' `setup-config codex` command (or the
equivalent `codex mcp add arbora -- arbora --transport stdio`) so Codex owns
its `config.toml` entry and no env, secret, working directory, or machine path
is copied.

1. **`arbora`**:
   - `--arbora stdio` (default): wires the installed portable launcher as
     `"command": "arbora", "args": ["--transport", "stdio"]`. Runtime
     topology and state resolve through AgentConfig, not client env fields.
   - `--arbora remote --arbora-url <url>`: wires `{"url": "<url>"}` — the
     Streamable-HTTP/remote shape every `agents/*` README documents as the
     alternative to stdio.
   - `--arbora skip`: no arbora entry is written.
2. **Auto-detected `agents/*` servers** — for every provider discovered on this
   install run (pip-installed or `--from-package`) that also declares an
   `[project.scripts]` `*-mcp` entry point, adds
   `"command": "uvx", "args": ["--from", "<pkg>[mcp]", "<pkg>-mcp"], "env":
   {"MCP_TOOL_MODE": "condensed"}` — the universal shape. Per-package tool
   toggles (`<X>TOOL`) and auth env vars are package-specific and are **not**
   guessed; the merged entry is a ready-to-fill-in starting point, matching
   what that package's own README documents.

**Interactive decision point.** `--interactive`/bare-TTY invocation asks,
per the picker in `install.py`'s `_run_interactive()`: *"Wire arbora as (1)
local stdio (installed console script), (2) a remote instance (enter URL), or (3)
skip?"* — mirrors the tool/provider pickers already there. Non-interactively,
`--arbora` defaults to `stdio` (never silently skipped, since an arbora
entry is the common case) unless `--no-mcp` is given.

## Ontology / skill / prompt auto-extension hook for the KG (new, partial)

After each install run (fleet-provider or `--from-package`), the installer
writes a small JSON manifest —
`$XDG_DATA_HOME/arbora/install-manifest.json` — recording, per
provider, which artifact types and how many were (re)installed this run and
when. This is the "make the artifacts **discoverable**" half of KG
auto-extension: any provider whose skills/prompts/ontologies changed is now
sitting in the canonical XDG tree the KG ingestion pipeline already scans.

**What this skill does NOT do** (by design — this is the arbora/medulla
side's job, not the installer's): actually parse the manifest, mint KG nodes, or
call `source_sync`. The installer prints the exact follow-up
(`source_sync source=all mode=delta` via the arbora MCP connection, or the
`meristem-source-integration` skill) rather than invoking it itself —
invoking a heavy KG-ingestion tool from inside a lightweight file-copy installer
would couple the two concerns and require a live arbora connection this skill
has no business assuming. If an arbora-side counterpart wants to consume
`install-manifest.json` directly (rather than re-scanning the whole XDG tree),
that consumer is **not yet built** — flagged as a deferred follow-up.

## Upstream skill updates

The catalog vendors skills from pinned upstream repositories listed in
`upstream-sources.toml` (for example the spec-kit command prompts as
`speckit-*`). To bring them to upstream's latest, work in a branch of the
`universal-skills` checkout and do the following, in order:

- Run `python scripts/sync_upstream_skills.py --update <source-id>` for each
  source. It moves the pin to upstream's latest commit and re-syncs the
  snapshot and the vendored skills, so the diff is reviewable.
- Run `python scripts/sync_upstream_skills.py --check --verify-pin`. It must
  pass. A failure means a vendored file was edited by hand; move that change
  into `universal_skills/overlays/<skill>/` and sync again.
- Run the repository tests and `uvx pre-commit run --all-files`.
- Commit the manifest, snapshot, vendored skills and overlays by explicit path,
  push the branch and open a pull request. Never push to the default branch.

Overlay files and the manifest format are specified by `US-CONTENT-R002`.

## Best Practices

- Prefer `--symlink` for the skill/skill-graph leg on any host you'll keep
  `pip install -U`-ing.
- Run with `--interactive` (or bare, TTY-attached) the first time on a new host —
  it walks tools, providers, AND the arbora wiring decision in one pass.
- Use `--from-package` while developing a new `agents/*` connector, before it's
  released to pip — no need to `pip install -e` first.
- After any run that changed provider content, follow the printed `source_sync`
  hint so the KG picks up the new/changed skills, prompts, and ontology.

## Resources
- `scripts/sync_upstream_skills.py` (repository root) — vendor, update and check
  skills from pinned upstream repositories.
- `scripts/install.py` — skill/skill-graph install core (unchanged logic from
  `skill-installer`) + the new `--from-package`/`--arbora`/ontology-prompt CLI
  wiring.
- `scripts/adapters.py` — per-agent-tool `SKILL.md` frontmatter contracts
  (unchanged).
- `scripts/providers.py` — ontology/prompt entry-point discovery + XDG
  materialization (meristem-import fast path + dependency-free fallback).
- `scripts/from_package.py` — parse an `agents/*` checkout's `pyproject.toml`
  entry-points and install directly from source.
- `scripts/mcp_setup.py` — arbora + fleet MCP config generation, merged via
  the bundled `mcp-installer`.
