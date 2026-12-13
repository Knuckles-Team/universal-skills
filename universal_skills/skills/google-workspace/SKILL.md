---
name: google-workspace
description: >-
  Interact with Gmail, Google Calendar, Google Chat, Google Docs, Google Drive,
  Google Sheets, and Google Slides. Use for searching or managing Workspace
  content, messages, files, events, documents, spreadsheets, or presentations.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '223459efa1dddd5e4bf6b3f17b6a7553ec57df124598f328c9d3104850e3d8a8'
  version: '1.9.0'
  author: Knuckles-Team
  domain: infrastructure
  skill_type: skill
  tags: [google, workspace, gmail, calendar, chat, docs, drive, sheets, slides, api]
---
# Google Workspace

## Overview

This skill consolidates all Google Workspace integrations into a single interface.

## Authentication

Configure `GOOGLE_WORKSPACE_OAUTH_CLIENT_ID` and
`GOOGLE_WORKSPACE_OAUTH_BROKER_URL` through AgentConfig or the process
environment. The broker must use HTTPS and must not contain embedded
credentials, a query, or a fragment. Keep its client secret in the broker's
secret manager; never place it in this skill or a generated config.

Each service has a scoped `auth.py` helper. Run
`python scripts/<service>/auth.py status`, then `login` when needed. Tokens are
stored only in the system keyring. The `token` command reports availability and
never prints token material. Never copy authorization URLs, OAuth state, or
tokens into logs, traces, reports, or chat.

Outbound API calls are restricted to the exact Google service hosts, reject
redirects and ambient proxies, use finite timeouts and bounded responses, and
verify TLS. For a managed trust chain, configure `SSL_CERT_FILE`, `SSL_CERT_DIR`,
or `REQUESTS_CA_BUNDLE` at runtime; the skill never persists those paths or the
certificate material. File and attachment uploads are limited to 32 MiB.

## Capabilities/Tools

### 1. Gmail (`scripts/gmail/`)
- **Usage**: `python scripts/gmail/gmail.py [command]`
- **Commands**: `search`, `read`, `send`, `reply`, `trash`

### 2. Google Calendar (`scripts/calendar/`)
- **Usage**: `python scripts/calendar/gcal.py [command]`
- **Commands**: `today`, `list`, `search`, `create`, `delete`

### 3. Google Chat (`scripts/chat/`)
- **Usage**: `python scripts/chat/chat.py [command]`
- **Commands**: `list-spaces`, `read-space`, `send-message`, `search`

### 4. Google Docs (`scripts/docs/`)
- **Usage**: `python scripts/docs/docs.py [command]`
- **Commands**: `read`, `create`, `append`, `replace`

### 5. Google Drive (`scripts/drive/`)
- **Usage**: `python scripts/drive/drive.py [command]`
- **Commands**: `search`, `list`, `find-folder`, `download`, `upload`, `create-folder`, `move`, `copy`, `rename`, `trash`

### 6. Google Sheets (`scripts/sheets/`)
- **Usage**: `python scripts/sheets/sheets.py [command]`
- **Commands**: `read`, `read-range`, `list-sheets`, `write`, `append`, `create`, `clear`

### 7. Google Slides (`scripts/slides/`)
- **Usage**: `python scripts/slides/slides.py [command]`
- **Commands**: `read`, `create`, `add-slide`, `add-text`

<!-- spec:begin -->
## Goal

Interact with Gmail, Google Calendar, Google Chat, Google Docs, Google Drive, Google Sheets, and Google Slides.

## Steps

1. Check authentication for the service you need with `python scripts/<service>/auth.py status` (for example `python scripts/gmail/auth.py status`).
   - Run: `python scripts/<service>/auth.py status`
   - Verify: It reports a stored token, and run `python scripts/<service>/auth.py login` if it does not.
2. When the target is a Doc, Sheet or Slide, find its ID first with `python scripts/drive/drive.py search "<name>"`.
   - Run: `python scripts/drive/drive.py search "<name>"`
   - Verify: The output lists the file and its `ID`.
3. Run the service command, for example `python scripts/sheets/sheets.py read <ID>` or `python scripts/gmail/gmail.py search "<query>"`.
   - Run: `python scripts/sheets/sheets.py read <ID>`
   - Verify: The output returns the expected content and not an HTTP error.
4. For writes (`send`, `write`, `append`, `upload`), re-read the result with the matching read command.
   - Run: `send`
   - Verify: The change appears, for example `python scripts/docs/docs.py read <ID>` shows the appended text.

## Outputs

- The change appears, for example `python scripts/docs/docs.py read <ID>` shows the appended text.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: It reports a stored token, and run `python scripts/<service>/auth.py login` if it does not | Run `python scripts/<service>/auth.py login` and finish the browser flow without pasting URLs into chat. |
| Step 2 fails | The check did not hold: The output lists the file and its `ID` | Stop, read the output of `python scripts/drive/drive.py search "<name>"`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: The output returns the expected content and not an HTTP error | Stop, read the output of `python scripts/sheets/sheets.py read <ID>`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: The change appears, for example `python scripts/docs/docs.py read <ID>` shows the appended text | Stop, read the output of `send`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| `auth.py status` reports no token | Login never completed or keyring entry missing | Run `python scripts/<service>/auth.py login` and finish the browser flow without pasting URLs into chat. |
| Login fails on broker configuration | `GOOGLE_WORKSPACE_OAUTH_BROKER_URL` missing or not HTTPS | Set `GOOGLE_WORKSPACE_OAUTH_CLIENT_ID` and an HTTPS broker URL without credentials, query or fragment through AgentConfig. |
| TLS verification error | A managed trust chain is not configured | Set `SSL_CERT_FILE` or `REQUESTS_CA_BUNDLE` to the CA bundle for this run and retry the command. |
| Upload rejected | File larger than the 32 MiB limit | Split or compress the file below 32 MiB and rerun the upload command. |

## Usage Notes
- When working with files (Docs, Sheets, Slides), it's often best to use the **Drive** tool to search for the file and get its `ID` first, then pass that `ID` to the respective tool.
- Resolve scripts relative to this skill root; do not persist machine-specific absolute paths.
