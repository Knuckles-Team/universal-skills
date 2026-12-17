---
name: database-tools
description: >-
  Connect to PostgreSQL, MySQL and MS SQL Server (MSSQL) databases to run SQL
  queries, inspect schemas, dump data and repair broken tables, depending on
  dialect. Use this skill whenever the user wants to connect to, query, or
  manage databases. Requires a connections.json file with credentials.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '046af55d5075f9a8a176347ee1174fcf5a62b94c15695b6ca74b1fb029df7850'
  version: '1.9.0'
  author: Knuckles-Team
  domain: infrastructure
  skill_type: skill
  tags: [database, sql, postgresql, mysql, mssql, querying, schema, data-extraction]
---
# Database Tools

## Overview
This skill combines tools for PostgreSQL, MySQL, and Microsoft SQL Server (MSSQL).

## Capabilities/Tools

You have three specialized query scripts located in `scripts/`:
- **PostgreSQL**: `scripts/postgres_query.py`
- **MySQL**: `scripts/mysql_query.py`
- **MSSQL**: `scripts/mssql_query.py`

These scripts allow you to securely connect to a database using predefined alias configurations, execute read/write queries, explain plans, and format output. DO NOT attempt to write your own `psycopg2` or `pymysql` wrappers; always use these scripts unless explicitly told otherwise.

## Permissions & Safety
The query scripts analyze every SQL statement before execution. Read-only queries (`SELECT`, `SHOW`, `EXPLAIN`) will execute directly. Write queries (`INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, etc.) will NOT execute implicitly.

## Setup
1. Check if `connections.json` exists in the skill root or your working directory. If it doesn't exist, create it from `connections.example.json`.
2. Add the user's database credentials securely to `connections.json`. The user must either provide these or tell you where to find them. Do NOT guess passwords.
3. Identify the connection by its top-level alias (e.g., `prod_db`, `local_test`).

## Usage

### PostgreSQL (`postgres_query.py`)
```bash
python scripts/postgres_query.py <connection_name> "<sql_query>" [--json] [--explain]
```

### MySQL (`mysql_query.py`)
```bash
python scripts/mysql_query.py <connection_name> "<sql_query>" [--json] [--explain]
```

### MSSQL (`mssql_query.py`)
```bash
python scripts/mssql_query.py <connection_name> "<sql_query>" [--json] [--explain]
```

<!-- spec:begin -->
## Goal

Connect to PostgreSQL, MySQL and MS SQL Server (MSSQL) databases to run SQL queries, inspect schemas, dump data and repair broken tables, depending on dialect. Use this skill whenever the user wants to connect to, query, or manage databases. Requires a connections.json file with credentials.

## Steps

1. Locate or create `connections.json`. Run `ls connections.json` and copy `connections.example.json` if missing.
   - Run: `connections.json`
   - Verify: The needed alias exists and that credentials came from the user, not guesses.
2. List configured databases for the dialect. Run `python scripts/postgres_query.py --list` (or `mysql_query.py` / `mssql_query.py`).
   - Run: `python scripts/postgres_query.py --list`
   - Verify: The target alias appears in the output.
3. Explore the schema before querying. Run `python scripts/postgres_query.py --db <alias> --tables`.
   - Run: `python scripts/postgres_query.py --db <alias> --tables`
   - Verify: The expected tables are listed.
4. Run a bounded read query. Run `python scripts/postgres_query.py --db <alias> --query "SELECT * FROM <table>" --limit 20`.
   - Run: `python scripts/postgres_query.py --db <alias> --query "SELECT * FROM <table>" --limit 20`
   - Verify: Rows return and the count respects the limit.
5. Gate any write query. Use the same script with `--query "UPDATE ... WHERE ..."` only after confirming the `WHERE` clause.
   - Run: `--query "UPDATE ... WHERE ..."`
   - Verify: A follow-up `SELECT` shows only the intended rows changed.

## Outputs

- A follow-up `SELECT` shows only the intended rows changed.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The needed alias exists and that credentials came from the user, not guesses | Run `--list`, then fix the alias or add the entry from `connections.example.json` |
| Step 2 fails | The check did not hold: The target alias appears in the output | Stop, read the output of `python scripts/postgres_query.py --list`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: The expected tables are listed | Stop, read the output of `python scripts/postgres_query.py --db <alias> --tables`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: Rows return and the count respects the limit | Run `--list`, then fix the alias or add the entry from `connections.example.json` |
| Step 5 fails | The check did not hold: A follow-up `SELECT` shows only the intended rows changed | Follow the script's prompt, confirm with the user, and narrow the `WHERE` clause |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `Database '<alias>' not found` | Alias missing from `connections.json` | Run `--list`, then fix the alias or add the entry from `connections.example.json` |
| Write query is blocked | Safety analysis blocks state-changing SQL without approval | Follow the script's prompt, confirm with the user, and narrow the `WHERE` clause |
| Connection refused or authentication failed | Wrong host, port, or credentials | Ask the user to confirm the credentials, test with `--list`, and never guess passwords |

## Best Practices
1. **Explore First**: Start by describing the database schema. Example: `SELECT table_name FROM information_schema.tables WHERE table_schema='public';`
2. **Limit Rows**: Always use `LIMIT N` or `TOP N` on initial `SELECT` queries to avoid massive outputs crashing your context window.
3. **Write Operations**: For state-changing operations, ensure you double-check conditions (e.g., proper `WHERE` clauses). The script will prompt for safety or block you based on configuration—follow the script's instructions.
