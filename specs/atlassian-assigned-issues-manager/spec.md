# US-ATLASSIAN-ASSIGNED-ISSUES-MANAGER — Query, flag, and update assigned Jira issues

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/atlassian-assigned-issues-manager/`
Part: skills.library — Skill library
Depends-on: intake-agent, processor-agent, validator-agent (specialist agents with tools).
Code: `tests/test_atlassian_assigned_issues_manager.py`

## User Scenarios & Testing

### User Story 1 - Retrieve assigned issues and flag stale tickets (Priority: P1)

An operations coordinator needs to automatically retrieve issues assigned to the current user, flag tickets older than 7 days, and map current coding progress to suggest new ticket backlogs.

**Acceptance Scenarios**.

1. **Given** a user, **When** the coordinator loads atlassian-assigned-issues-manager, **Then** it queries assigned and stale issues (atlassian_jira_issue, JQL assignee=currentUser() and statusCategory!=Done and assignee=currentUser() and updated<=-7d, verified non-empty assigned_issues and stale_issues), presents the dashboard to the user and asks for progress notes (progress_inputs records user reply or explicit skip for each stale issue), drafts updates via atlassian_jira_comment or drafts new backlog tickets (update_results shows each comment created or draft awaiting approval), and persists with graph_write (graph_query returns new nodes with issue keys).

## Edge Cases

- No assigned issues: report and exit.
- User skips all stale issues: report without updates.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes four steps across three specialist agents. Rows: `US-ATLASSIAN-ASSIGNED-ISSUES-MANAGER-R001`, `US-ATLASSIAN-ASSIGNED-ISSUES-MANAGER-R001.1` to `.4`.
- **FR-002**: The workflow flags tickets older than 7 days. Rows: `US-ATLASSIAN-ASSIGNED-ISSUES-MANAGER-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-ATLASSIAN-ASSIGNED-ISSUES-MANAGER-R003`.

## Success Criteria

- **SC-001**: The workflow queries, presents, drafts, and persists. Rows: `US-ATLASSIAN-ASSIGNED-ISSUES-MANAGER-R001.1` through `.4`.
- **SC-002**: Stale tickets are flagged. Rows: `US-ATLASSIAN-ASSIGNED-ISSUES-MANAGER-R002`.

## Assumptions

- The operations-coordinator agent is available.
- atlassian-agent (atlassian_jira_issue, atlassian_jira_comment) is accessible.
- graph_query and graph_write are accessible.

## Why a new spec

No spec owns the atlassian-assigned-issues-manager workflow that retrieves and flags assigned Jira issues.

## Scope and interfaces

In scope: the atlassian-assigned-issues-manager workflow skill and its four steps across three specialist agents.

Out of scope: the individual Jira issues, the atlassian-agent MCP server, and the graph database.
