# US-GOOGLE-WORKSPACE — Interact with Gmail, Calendar, Chat, Docs, Drive, Sheets, Slides

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/google-workspace/`
Part: skills.library — Skill library
Depends-on: Google Workspace OAuth (Gmail, Calendar, Chat, Docs, Drive, Sheets, Slides scripts).
Code: `tests/test_google_workspace.py`

## User Scenarios & Testing

### User Story 1 - Search and manage all Workspace content (Priority: P1)

An operator needs to interact with Gmail (search, read, send, reply, trash), Google Calendar (today, list, search, create, delete), Google Chat, Google Docs, Google Drive, Google Sheets, and Google Slides. Authentication uses OAuth configured through AgentConfig with client secret in broker secret manager.

**Acceptance Scenarios**.

1. **Given** a Workspace task, **When** the operator loads google-workspace, **Then** it authenticates (GOOGLE_WORKSPACE_OAUTH_CLIENT_ID + broker URL from AgentConfig, tokens stored only in system keyring), and executes the appropriate service script (scripts/<service>/auth.py status/login/token, scripts/<service>/<service>.py for queries). The workflow never copies URLs, OAuth state, or tokens into logs, traces, reports, or chat.

### User Story 2 - Enforce security restrictions (Priority: P1)

Outbound API calls are restricted to exact Google service hosts, reject redirects and ambient proxies, use finite timeouts and bounded responses, and verify TLS.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads the Authentication section, **Then** it finds the explicit security restrictions: exact host allowlist, no redirects, finite timeouts, bounded responses, TLS verification.

## Edge Cases

- OAuth token missing: run login and retry.
- API call fails: check rate limits and retry.
- Token expiry: run status and login if needed.

## Requirements

- **FR-001**: The workflow supports seven Google Workspace services. Rows: `US-GOOGLE-WORKSPACE-R001`, `US-GOOGLE-WORKSPACE-R001.1` to `.7`.
- **FR-002**: The workflow enforces security restrictions on API calls. Rows: `US-GOOGLE-WORKSPACE-R002`.
- **FR-003**: The workflow never stores tokens in logs or reports. Rows: `US-GOOGLE-WORKSPACE-R003`.

## Success Criteria

- **SC-001**: The workflow supports Gmail, Calendar, Chat, Docs, Drive, Sheets, and Slides. Rows: `US-GOOGLE-WORKSPACE-R001.1` through `.7`.
- **SC-002**: No tokens appear in logs or reports. Rows: `US-GOOGLE-WORKSPACE-R003`.

## Assumptions

- AgentConfig is available with OAuth client configuration.
- Google Workspace API is accessible.
- System keyring is available for token storage.

## Why a new spec

No spec owns the google-workspace skill that interacts with Gmail, Calendar, Docs, Drive, Sheets, Slides, and Chat.

## Scope and interfaces

In scope: the google-workspace skill and its seven service integrations.

Out of scope: the individual Google Workspace services, the OAuth broker, and the system keyring.
