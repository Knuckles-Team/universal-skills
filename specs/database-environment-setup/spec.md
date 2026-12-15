# US-DATABASE-ENVIRONMENT-SETUP — Provision the graph store and Postgres environment

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/database-environment-setup/`
Depends-on: arbora (graph_configure tool), OpenBao/Vault, container-manager-mcp (optional).
Code: `tests/test_database_environment_setup.py`

## User Scenarios & Testing

### User Story 1 - Set up the graph store and Postgres with AGE/pgvector (Priority: P1)

A sysadmin needs to provision the database environment from credentials: push the ontology to the production graph store (prod) or a local SPARQL endpoint (dev), stand up Postgres with AGE + pgvector + ParadeDB pg_search, wire the durable backend, and backfill graph relationships into AGE. Resolves secrets from OpenBao/Vault with .env fallback.

**Acceptance Scenarios**.

1. **Given** credentials (from OpenBao or .env), **When** the sysadmin loads database-environment-setup, **Then** it resolves credentials (grep `STARDOG_ENDPOINT` in .env or vault:// path resolves), chooses environment (prod or dev) and Postgres mode (managed_image or existing), verifies Postgres extensions (age, vector, pg_search present or listed as missing), runs end-to-end setup (graph_configure action=setup_databases, runs verify_postgres, configure_backend, publish_ontology, backfill_to_age, verify_sparql without failures), and confirms consumption by querying SPARQL (returns rows).

### User Story 2 - Enforce extension verification (Priority: P1)

The workflow must verify that age, vector, and pg_search are present before provisioning.

**Acceptance Scenarios**.

1. **Given** the Postgres configuration, **When** the test reads Step 3, **Then** it finds the explicit "age, vector, pg_search present" verification requirement.

## Edge Cases

- Extensions missing: install them before provisioning.
- SPARQL query returns no rows: check ontology publication and retry.
- OpenBao/Vault unreachable: fall back to .env.

## Requirements

- **FR-001**: The workflow invokes seven steps. Rows: `US-DATABASE-ENVIRONMENT-SETUP-R001`, `US-DATABASE-ENVIRONMENT-SETUP-R001.1` to `.7`.
- **FR-002**: The workflow enforces extension verification. Rows: `US-DATABASE-ENVIRONMENT-SETUP-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-DATABASE-ENVIRONMENT-SETUP-R003`.

## Success Criteria

- **SC-001**: The workflow provisions the graph store and Postgres with AGE/pgvector/pg_search. Rows: `US-DATABASE-ENVIRONMENT-SETUP-R001.1` through `.7`.
- **SC-002**: All required extensions are verified before provisioning. Rows: `US-DATABASE-ENVIRONMENT-SETUP-R002`.

## Assumptions

- arbora (graph_configure tool) is available.
- OpenBao/Vault is accessible (or .env fallback).
- container-manager-mcp is available (optional).

## Why a new spec

No spec owns the database-environment-setup skill that provisions the graph store and Postgres with AGE/pgvector.

## Scope and interfaces

In scope: the database-environment-setup skill and its seven steps.

Out of scope: the graph store server, the Postgres instance, the AGE/pgvector/pg_search extensions, and the graph database.
