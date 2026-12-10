# US-DATABASE-TOOLS — Connect to, query, and manage SQL databases

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/database-tools/`
Part: skills.library — Skill library
Depends-on: postgres_query.py, mysql_query.py, mssql_query.py (scripts).
Code: `tests/test_database_tools.py`

## User Scenarios & Testing

### User Story 1 - Connect to and query PostgreSQL/MySQL/MSSQL (Priority: P1)

A developer needs to connect to, query, or manage databases (PostgreSQL, MySQL, MSSQL). The workflow uses predefined connection aliases from connections.json, executes SQL queries (SELECT/SHOW/EXPLAIN directly, write queries require manual approval), inspects schemas, dumps data, and repairs broken tables.

**Acceptance Scenarios**.

1. **Given** a database connection alias, **When** the developer loads database-tools, **Then** it checks connections.json (creates from example if absent), identifies the connection by alias (prod_db, local_test), and executes the SQL query via the appropriate script (postgres_query.py / mysql_query.py / mssql_query.py) with optional --json and --explain flags.

### User Story 2 - Enforce read-only vs write separation (Priority: P1)

Read-only queries (SELECT, SHOW, EXPLAIN) execute directly. Write queries (INSERT, UPDATE, DELETE, DROP, ALTER) do NOT execute implicitly — they require explicit approval.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads the Permissions section, **Then** it finds the explicit "Read-only queries execute directly" and "Write queries do NOT execute implicitly" rules.

## Edge Cases

- connections.json missing: create from example.
- Write query needs approval: prompt the user and execute on approval.
- Script fails: check connection details and retry.

## Requirements

- **FR-001**: The workflow supports three database dialects. Rows: `US-DATABASE-TOOLS-R001`, `US-DATABASE-TOOLS-R001.1` to `.3`.
- **FR-002**: The workflow enforces read-only vs write separation. Rows: `US-DATABASE-TOOLS-R002`.
- **FR-003**: The workflow has setup and safety procedures. Rows: `US-DATABASE-TOOLS-R003`.

## Success Criteria

- **SC-001**: The workflow connects to PostgreSQL, MySQL, and MSSQL. Rows: `US-DATABASE-TOOLS-R001.1` through `.3`.
- **SC-002**: Read-only queries execute directly, writes require approval. Rows: `US-DATABASE-TOOLS-R002`.

## Assumptions

- connections.json is available with valid connection aliases.
- The appropriate database drivers are installed for each dialect.

## Why a new spec

No spec owns the database-tools skill that connects to, queries, and manages SQL databases.

## Scope and interfaces

In scope: the database-tools skill and its three dialect scripts.

Out of scope: the individual database servers, the query scripts, and the connections.json file.
