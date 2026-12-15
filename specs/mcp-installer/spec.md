# US-MCP-INSTALLER — Install and merge MCP config for supported clients

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `AGENT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/mcp-installer/`
Depends-on: install.py script, MCP config JSON, supported client config files.
Code: `tests/test_mcp_installer.py`

## User Scanners & Testing

### User Story 1 - Merge MCP config into supported clients (Priority: P1)

An operator needs to install and merge a pre-configured MCP JSON file for a supported client (`windsurf`, `claude`, `claude-desktop`, `opencode`, `antigravity`, `arbora`, `devin`, or an explicit JSON target). For the `codex` client type, register via its native command.

**Acceptance Scanners**.

1. **Given** a client type and an MCP config file, ** When** the operator loads mcp-installer, ** Then** it runs install.py to merge the config into the supported client path (windsurf: `~/.codeium/windsurf/mcp_config.json`, claude: `~/.claude.json`, claude-desktop: `~/.config/Claude/claude_desktop_config.json`, opencode: `~/.config/opencode/mcp.json`, antigravity: `~/.gemini/antigravity/mcp_config.json`, arbora: `~/.config/arbora/mcp_config.json`, devin: `~/.config/devin/mcp_config.json`), and for the `codex` client type it uses `codex mcp add arbora -- arbora --transport stdio` instead.

## Edge Cases

- Client config file missing: create parent directories and file.
- JSON merge fails: validate JSON and retry.
- The `codex` registration fails: use the native `codex mcp add` command.

## Requirements

- **FR-001**: The workflow supports eight client types plus the `codex` client type. Rows: `US-MCP-INSTALLER-R001`, `US-MCP-INSTALLER-R001.1` to `.4`.
- **FR-002**: The workflow uses the native `codex mcp add` command for the `codex` client type, not JSON merge. Rows: `US-MCP-INSTALLER-R002`.
- **FR-003**: The workflow validates JSON before merge. Rows: `US-MCP-INSTALLER-R003`.

## Success Criteria

- **SC-001**: The workflow merges config into the target client. Rows: `US-MCP-INSTALLER-R001.1` through `.4`.
- **SC-002**: The `codex` client type uses the native command, not JSON merge. Rows: `US-MCP-INSTALLER-R002`.

## Assumptions

- install.py script is available.
- The target client's config directory exists or can be created.

## Why a new spec

No spec owns the mcp-installer skill that merges MCP config for supported clients.

## Scope and interfaces

In scope: the mcp-installer skill and its eight client types.

Out of scope: the individual MCP servers, the config files, and the JSON merge logic.
