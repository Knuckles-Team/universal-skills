# US-UNIVERSAL-INSTALLER — Install and wire the fleet contribution surface into an agent tool

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CORE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/universal-installer/`
Depends-on: skills, skill-graphs, workflows, ontologies, prompts, MCP config for arbora.
Code: `tests/test_universal_installer.py`

## User Scanners & Testing

### User Story 1 - Install the whole fleet contribution surface into an agent tool (Priority: P1)

An operator needs to install and wire the whole fleet contribution surface into an agent tool in one step: skills, skill-graphs, skill-workflows, ontologies, prompts, plus MCP config for arbora (portable local stdio or remote instance). Supports the target tools (`claude`, `claude-desktop`, `windsurf`, `opencode`, `openclaw`, `antigravity`, `codex`, `devin`, `cursor`, `grok`, `zed`, `arbora`, `agent-terminal-ui`, or a custom path).

**Acceptance Scanners**.

1. **Given** an agent tool to install into, ** When** the operator loads universal-installer, ** Then** it installs skills/skill-graphs/skill-workflows into the target tool's skill directory, installs ontologies and system prompts into the canonical Arbora XDG tree ($XDG_DATA_HOME/arbora/{prompts,ontologies}/<provider>/…), generates/patches JSON-client MCP configuration with portable arbora stdio entry (or remote URL), plus auto-detected agents MCP server, and supports pip-installed providers or agents project checkout.

## Edge Cases

- Target tool not supported: ask user for a supported tool or custom path.
- XDG directory missing: create it.
- MCP config patch fails: fix JSON and retry.

## Requirements

- **FR-001**: The workflow installs five artifact types: skills, skill-graphs, skill-workflows, ontologies, prompts. Rows: `US-UNIVERSAL-INSTALLER-R001`, `US-UNIVERSAL-INSTALLER-R001.1` to `.5`.
- **FR-002**: The workflow generates/patches JSON-client MCP configuration. Rows: `US-UNIVERSAL-INSTALLER-R002`.
- **FR-003**: The workflow supports pip-installed providers or project checkout. Rows: `US-UNIVERSAL-INSTALLER-R003`.

## Success Criteria

- **SC-001**: The workflow installs all five artifact types and generates MCP config. Rows: `US-UNIVERSAL-INSTALLER-R001.1` through `.5`.
- **SC-002**: JSON-client MCP configuration is generated/patched. Rows: `US-UNIVERSAL-INSTALLER-R002`.

## Assumptions

- The target agent tool directory is writable.

## Why a new spec

No spec owns the universal-installer skill that installs the whole fleet contribution surface.

## Scope and interfaces

In scope: the universal-installer skill and its five artifact installations.

Out of scope: the individual artifact files, the target agent tool directories, and the MCP configuration.
