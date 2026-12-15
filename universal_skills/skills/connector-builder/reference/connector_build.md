# How to build each part

The rationale behind the one-shot generation: what every part of a connector
repository is, who owns it and how the generated tree stays inside the fleet
rules. The brief format and the commands live in `SKILL.md`; the authority
table and the delivery rules live in `connector_contracts.md` and
`backend_contracts.md`.

## The generated tree

    <fleet>/
      pyproject.toml                 name, version (only here), one SDK dependency, the `test` extra, one entry point
      pytest.ini                     60-second timeout, testpaths, the `spec(row_id)` marker
      LICENSE                        MIT
      README.md                      title, badges, Overview, Tools table, Data sources, Installation, Configuration table, Specifications, Development, License
      AGENTS.md                      connector section + Release section (bump first, tag last)
      .pre-commit-config.yaml        the pipelines reference config (connector-standard, secrets, spec, dependency-readiness)
      .github/spec-dashboard.json    connector-owned source selection for the shared dashboard
      .github/workflows/connector.yml      the one CI caller: a byte copy of the pipelines `templates/workflows/connector.yml`
      docs/index.md                   minimal source for the Pages job of the connector pipeline (published on a `v*` tag)
      <pkg>/__init__.py              connector = Connector(...) — the SDK serves the condensed surface from it
      <pkg>/__main__.py              from scion_sdk import run; run()
      <pkg>/api_client.py             one public method per operation (REST) or per vector (CLI)
      <pkg>/tools.py                  CLI connectors only: register_cli_tools(mcp) — one tool per declared vector
      <pkg>/auth.py                    one `client_factory` declaration per upstream (REST); the settings the CLI reads (CLI)
      <pkg>/connector_sources.py      SOURCES = (source_meta(tool=...), ...)
      <pkg>/connector_contracts.py    CONTRACTS, LINKS, LOCATIONS, ROLES — the aggregator, from the start
      <pkg>/prompts/*.json            served prompts (operator, steward)
      <pkg>/skills/<name>/SKILL.md    one operations skill + the repository development skill
      <pkg>/ontology/<short>.ttl      record classes with their catalog parents + the join properties
      .specify/memory/constitution.md  inherits the organization constitution; connector articles
      specs/README.md  specs/<CONN-ID>/{spec,plan,requirements,research,tasks,test-spec,quickstart}.md, checklists/requirements.md (status computed, never committed)
      tests/test_api_client.py       tests of the connector's own client logic only
      tests/test_ontology.py          the join-property test of the generated ontology

The scaffold writes only connector-owned delivery callers and content. It
writes exactly one workflow, `.github/workflows/connector.yml`; the old
`pipeline.yml`, `connector-pr.yml` and `pages.yml` are retired (PIPE-RELEASE-R018).
The reusable connector pipeline, Pages job, dashboard renderer, hook
implementations, release jobs, container files, attestations and shapes remain
owned by `pipelines` or the SDK. Shared theme assets are intentionally not
generated; the pipeline takes them from `pipelines`. Refresh
`scripts/templates/connector.yml` by copying the pipelines template, never by
editing it.

Do not add `mcp_server.py`, `_version.py`, `.bumpversion.cfg`, `docker/` files,
`certification.json`, a shapes file, `mcp_config.json`, `conftest.py`,
`kg_ingest.py` boilerplate or copies of SDK tests: the SDK and pipelines own
them, and everything the connector offers is served over MCP.

## Parts

1. **Tools: the condensed surface.** Each brief operation is one public
   method of the upstream's `Api` class; each CLI vector is one public method
   of `Api`. Layer 2 is the SDK's condensed surface: one tool per resource,
   named `<prefix>_<resource>`, with a `method` parameter selecting the
   operations it serves (`Connector(api=..., get_client=...)` for REST; the
   generated `<pkg>/tools.py` `register_cli_tools` for CLI vectors). The HTTP
   verb in the method docstring — the summary on the first line, `VERB /path`
   on its own line — sets the risk class: GET is read-only, PUT and POST
   write, DELETE is destructive and asks the caller to confirm. A read-only
   CLI vector tool carries the read-only annotation. A destructive CLI vector
   is declared through the SDK destructive-ops mechanism:
   `@destructive_actions("<vector>")` plus `guard_destructive` before the
   run, and the tool takes no `action` parameter. Check the served surface
   against the operation census with `scripts/check_tool_parity.py`.
2. **Data sources: declared data.** `connector_sources.py` holds `SOURCES`
   built with `source_meta(tool=..., source_id=..., record_type=...,
   id_field=..., ontology_class=..., fields={...})`, plus optional `FIELD_SETS`
   and `SCHEMA_VERSION`. The SDK builds the declaration with `load_declaration`
   and serves it as `connector://resources`. Write no manifest file and no
   `declaration()` function. Set `record_type` to the ontology class name and
   `id_field` to `id`: the graph check refuses an ingest source whose record
   class is not the domain of a declared join property.
3. **Ontology: parents from the declared catalog.** `ontology/<short>.ttl` in
   the pack namespace. Every record class carries `rdfs:subClassOf` the
   specific parent the brief or recipe names plus `core:Concept` as the second
   parent (one parent when both are the same class). The parents come only
   from the catalog data scion-sdk ships (`scion_sdk.ontology.core_catalog`,
   compiled from the pinned medulla source); the scaffold never carries a
   hand-written class list, and a parent the catalog does not declare refuses
   with `PARENT_UNDECLARED`. The pack never `owl:imports` the parent ontology;
   the SDK pack builder scopes the imports at build time. Before a tree is
   written the scaffold parses every generated ontology with rdflib and refuses
   a file that does not parse (`ONTOLOGY_PARSE`) or a class with no `rdfs:subClassOf`
   path to a declared class (`ORPHAN_CLASS`) — the engine's orphan rule. Check
   with `pipelines-hook connector-ontology-map graph-check`.
4. **Tool-use contracts, links and data locations.** `connector_contracts.py`
   holds `CONTRACTS` (`ToolUseContract(task=..., steps=(ToolStep(tool=...,
   params=..., result=..., refusals=(Refusal(code=..., when=...),)), ...))`),
   `LINKS` (`SurfaceLink(task=..., tools=..., prompts=..., skills=...)`) and
   `LOCATIONS` (`DataLocation(name=..., holds=..., instance=..., read_tool=...)`),
   all from `scion_sdk.surface_contracts`. The generated aggregator holds
   every declaration of the brief as a literal, from the start — no sample
   contracts to replace by hand — inside the 300-line KISS cap. Name only
   served tools, prompts and skills, and only ontology classes the connector
   declares. Write every argument as a literal, so the pipelines
   `connector-surface-audit` gate reads it statically. The SDK renders the
   declarations as the `contracts.ttl` ontology resource and checks them with
   its `surface_complete` conformance check.
5. **Prompts and skills.** Prompts are `prompts/<name>.json`, served as fastmcp
   prompts with title, description, identity, metadata and the `serves` class.
   Skills are `skills/<name>/SKILL.md` directories served by the SDK skills
   provider. The generated guardrails list the write and destructive tools as
   `approval_required`.
6. **Use SDK components, never your own.** Auth, TLS, delegation and credential
   rotation: `client_factory` with one declaration (`Bearer`, `ApiKey`,
   `Basic`, `ClientCredentials`, `RefreshToken`, `SessionLogin`, `NoAuth`).
   Paging: `PaginationIterator`. Limits: `RateLimiter`. GraphQL:
   `GraphQLClient` (`scion-sdk[graphql]`). Vector search: the SDK `vector`
   extra. Optional dependencies are SDK extras only. Do not pin `requests`,
   `httpx` or `gql` as connector dependencies (the generated tests import
   `httpx` and `rdflib` directly; their floors mirror the SDK's own pins).
7. **Refusals: one typed path.** The generated id guard imports `RefusalError`
   from `scion_sdk.exceptions` and raises `RefusalError("NOT_FOUND", message)`:
   the typed refusal is the one refusal path of the generated tree and no
   `ValueError` fallback exists anywhere in it. The dependency floor is
   `0.17.0`: it carries `RefusalError`, the typed refusal on an HTTP error
   status and the per-source field maps. A CLI run killed
   at its timeout refuses with `TIMEOUT`; a missing executable refuses with
   `CLI_NOT_FOUND`.
8. **Server.** The `scion_sdk.connector` entry point
   (`<fleet> = "<pkg>:connector"`) and the console script
   `<fleet> = "scion_sdk.cli:serve"` start the server: health route,
   middleware, transports, content, metadata version. Write no server
   bootstrap.
9. **Tests.** Write tests of your own client logic only: the generated REST
   tests drive `httpx.MockTransport` and assert the path, the query, the body
   and the refusal of each operation; the generated CLI tests drive a fake
   executable and assert the vector, the bound, the sandbox and the artifacts.
   The SDK pytest plugin generates the fleet-name, content, ontology, source,
   startup and version tests in any environment that installs the SDK. Copy
   none of them; add no `conftest.py`.
10. **Version and release.** The version lives in `pyproject.toml` only; read
    it with `importlib.metadata`. Pipelines bumps it, renders the container
    files, and generates the ontology shapes at build time. The shared
    workflows publish to PyPI and Docker Hub. Check a new connector with
    `connector-name --strict`, the `connector-standard` file check and
    `connector-ontology-map graph-check` before the first push.

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `--check-name` exits 2 | A lookup could not complete or the name is not `<creative-name>-connector` | Fix the name; never generate on a lookup that cannot complete (`NAME_LOOKUP_OFFLINE`) |
| `--brief` refuses with `BRIEF_*` | The brief violates the schema; the refusal names the schema path | Fix the named path and regenerate; a refused brief writes nothing |
| `--brief` refuses with `PARENT_UNDECLARED` | The record parent is not in the declared catalog of the pinned medulla release | Name a parent the catalog declares, or pass the full core IRI; never add a hand-written class list |
| `--brief` refuses with `ONTOLOGY_PARSE` or `ORPHAN_CLASS` | A generated ontology does not parse or a class has no path to a declared class | The generator renders both from the brief; re-run, and report the renderer bug with the refusal text |
| `--brief` refuses with `BRIEF_CONTRACTS_OVER_CAP` | The aggregated contracts module exceeds the 300-line KISS cap | Split the brief into two connectors; the aggregator is one module |
| `check_tool_parity.py` reports a tool count mismatch | An operation is missing from `Api`, or a served condensed tool lost its `method` parameter | Add one public `Api` method per missing operation; the script reads the served census and fails a condensed tool without its `method` parameter — then re-run it |
| `graph-check` fails on the ontology | A class lacks a catalog parent or the pack `owl:imports` the core ontology | Give the class its dual catalog parents and remove the `owl:imports` line |
| Scaffold writes unwanted boilerplate | Files like `mcp_server.py` or `conftest.py` were added by hand | Delete them: the SDK and pipelines own those files and serve everything over MCP |

## Contracts

- Preserve 100% of the supported source operation catalog across API and MCP
  surfaces. Require deterministic inventory, schema and dispatch parity;
  distinguish mocked transport coverage from live endpoint checks. Do not
  replace a full integration with placeholder or selected operations.
- Keep vendor requests and pagination in the API client. MCP tools validate
  inputs and use SDK registration; they do not bypass authorization or effect
  controls.
- Use typed SDK ingestion. Source adapters and write-back ports require their
  applicable conformance checks.
- Preserve user scope, authorization and credential-reference boundaries.
  Scaffolding does not authorize external writes, deployment, credential
  creation, publication or changes to live services.
- Keep generated files environment-neutral. Never generate credentials, private
  endpoints, personal identities, a committed .env or a TLS-verification
  bypass.
- A generated repository is hook-clean and needs no hand edit: every file is
  ruff-check and ruff-format clean, and the repository passes its own full
  suite, `connector-name --strict`, the `connector-standard` check, the
  ontology graph check and the SDK conformance plugin as generated.
