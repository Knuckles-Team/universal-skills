# US-CONNECTOR-BUILDER — The connector-builder scaffold builds connectors on SDK components

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R019.1`, `SCION-CONNECTOR-CONTROL-R028.4`, `SCION-QUALITY-RELEASE-R005.1`, `SCION-SOURCE-INGEST-R004.29`, `SCION-CONNECTOR-CONTROL-R916.2`, `SCION-CONNECTOR-CONTROL-R916.5`, `SCION-CONNECTOR-CONTROL-R916.7`, `SCION-CONNECTOR-CONTROL-R916.8`, `PIPE-GATES-R014`.

References: [SCION-CENTRALIZED-CAPABILITIES](https://github.com/Knuckles-Team/scion-sdk/blob/main/specs/centralized-capabilities/spec.md)

## Purpose and user stories

A maintainer runs the `connector-builder` scaffold to start a connector. The generated connector holds only what is specific to one external system and uses SDK components for the server, tests, version lookup and auth. The shared pipelines own gates, container files and release.

## User scenarios and testing

### User Story 1 - Start a connector from the scaffold (Priority: P1)

A maintainer runs the scaffold for a new external system and gets a connector that holds only what is specific to that system, so that the SDK and pipelines own everything shared.

**Acceptance scenarios**

1. Given a fleet name, When the maintainer runs the scaffold, Then it writes exactly the minimal connector tree and none of the SDK-owned or pipelines-owned files.
2. Given the same fleet name, When the maintainer runs the scaffold twice in clean directories, Then the two trees are byte-identical.
3. Given a file that already exists in the output directory, When the scaffold runs, Then it leaves that file unchanged.

### User Story 2 - Pass the shared gates on the first push (Priority: P1)

A maintainer pushes the generated connector and the shared gates pass without edits.

**Acceptance scenarios**

1. Given a generated connector, When the connector-name and connector-standard gates run, Then they pass.
2. Given the generated ontology, When the ontology graph check runs against the core ontology, Then it raises no finding.
3. Given the generated package, When the SDK conformance plugin runs, Then it passes.

### User Story 3 - Serve one tool per API operation (Priority: P2)

A client of the generated connector sees one MCP tool per API operation with a risk class that follows the verb.

**Acceptance scenarios**

1. Given the generated `Api` class, When the SDK serves it, Then each public method is one tool and none takes an `action` or `params_json` argument.

### User Story 4 - Complete surface and agent definitions from day one (Priority: P1)

A maintainer generates or completes a connector and gets tool-use contracts, links, data locations and agent-definition prompts, so that arbora can build agents from it and the surface gate passes.

**Acceptance scenarios**

1. **Given** a fleet name, **When** the scaffold runs, **Then** `connector_contracts.py` names only generated tools, prompts, skills and classes.
2. **Given** an existing connector without prompts, skills or contracts, **When** `complete` runs, **Then** it adds them, and a second run changes nothing.
3. **Given** a generated prompt, **When** it is read, **Then** it is an operator or business-role agent definition linked to its tools and skills.

### User Story 5 - Generate the tools from an API description (Priority: P1)

A maintainer points the scaffold at an OpenAPI document and gets a connector with one tool per operation, so that nobody hand-writes the client or the contracts.

**Acceptance scenarios**

1. **Given** an OpenAPI 3 document, **When** the maintainer runs the scaffold with `--openapi`, **Then** the `Api` class holds one method per operation and the connector serves one tool each.
2. **Given** a destructive operation, **When** the connector serves it, **Then** it carries the destructive annotation and asks for confirmation.
3. **Given** the optional upstream switch is off, **When** the connector starts, **Then** it serves its API tools alone.

### User Story 6 - Start at the fleet standard (Priority: P1)

A maintainer generates a connector and gets the files and content the fleet converges on, so that the first push passes CI and the spec gates without hand edits.

**Acceptance scenarios**

1. Given a fleet name, When the maintainer runs the scaffold, Then the tree carries one connector workflow, a licence, `pytest.ini`, the `test` extra and the standard README.
2. Given a generated connector, When the pipelines spec gate runs, Then only the pending reviewer is reported.
3. Given a generated tool that takes an id, When it is called with an empty id, Then it refuses with `NOT_FOUND` before any request.

### User Story 7 - Find one builder (Priority: P2)

A maintainer looks for the connector builder and finds one skill and one command, both in the connector SDK (`US-CONNECTOR-BUILDER-R038`).

**Acceptance scenarios**

1. **Given** this package is installed, **When** a person lists its skills, **Then** no connector builder is listed and `prompt-builder` names the SDK's skill.

## Edge Cases

- `complete` never overwrites a file; an `owl:imports` of the core ontology yields a printed suggestion only.
- A wrapped connector declares its contracts over the registry tools it always serves.

- A fleet name with a trailing `-mcp` or mixed case maps to one package and display name.
- A document with a duplicate operation name, an external `$ref` or an `action` argument refuses with a typed code and writes nothing.
- An existing output directory with some generated files keeps those files and writes only the missing ones.
- A generated connector never imports `requests` or `httpx` and never disables TLS verification.

## Assumptions

- The SDK floor is 0.15.1 and the generated dependency stays below 0.16.
- The pipelines gates and the core ontology revision are fetched by the tests and need no local checkout.
- Existing connectors are migrated by their own repositories, not by this scaffold.

## Requirements and acceptance

The rows are in [requirements.md](requirements.md). The proving tests are in [test-spec.md](test-spec.md).

## Why a new spec

The search covered `specs/` of this repository. `US-PAGES` owns published documentation and `US-WEB-RESEARCH` owns the web skills. No spec owns the connector scaffold.

## Scope and interfaces

In scope: `universal_skills/skills/connector-builder/` (`SKILL.md`, `scripts/scaffold_connector.py`).

Out of scope: the SDK capabilities themselves (SDK owns them), the pipelines hook bodies (pipelines owns them), and migrating existing connectors (each connector repository owns its own fix).
