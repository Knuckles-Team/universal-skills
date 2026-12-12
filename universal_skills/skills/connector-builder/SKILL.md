---
name: connector-builder
description: >-
  Build or update an SDK-only MCP connector package: it depends on
  scion-sdk alone (never the agent control plane) and follows shared
  pipelines standards. Use when wrapping REST or GraphQL APIs from schemas or
  documentation, exposing a CLI through MCP, or updating connector registration,
  package content, ingestion contracts, and repository scaffolding.
license: MIT
metadata:
  spec_digest: 'de3051b301e258686444b8a7fa1b9e04d7f4e448c804165eccc39a16e3bec24a'
  version: '1.8.0'
  author: Knuckles-Team
  domain: agent-tools
  skill_type: skill
  tags: [mcp, development, protocol, tools, api, cli]
---

# Connector Builder

Build one MCP-only connector package on the SDK's components. A connector depends on
`scion-sdk[mcp]>=0.15.1,<0.16` and nothing else from the agent ecosystem: no
agent server, no LLM client, no provider entry points. The connector holds only what
is specific to one external system; the SDK and the shared pipelines own the rest.

Use current main revisions of
[scion-sdk](https://github.com/Knuckles-Team/scion-sdk) and
[pipelines](https://github.com/Knuckles-Team/pipelines) as the authority. Record the
revisions you read.

## Scaffold a connector

    python3 scripts/scaffold_connector.py example-mcp --output-dir /path/to/output

One command writes the whole project: the repository, `images/<fleet>/`,
`services/<fleet>/k8s/manifests.yaml` and `onboarding/<fleet>/` (workspace and
arbora entries). Options:

- `--wrap-mcp <url-or-command>`: wrap an existing MCP server. The SDK upstream
  registry serves its typed tools as `<namespace>_<tool>`; the generated
  `governance.py` adds write approval, a scope allow list (`--scope-arg`),
  typed refusals and audit. The upstream URL goes to the service manifest only.
- `--openapi <spec>`: extract the operations of an OpenAPI 3 document (JSON or
  YAML) and generate one `Api` method per operation, with the client tests,
  sources, contracts, prompts and skill that name them. `--spec-surface <list>`
  does the same from a recorded operation list (`scripts/api_surface.py` states
  its format). The risk class follows the verb and the SDK name tokens. A document
  that the extractor refuses (`SURFACE_*` code) writes nothing.
- `--geospatial <CLASS>`: the geospatial live-feed recipe. `<CLASS>` is one of
  the twenty classes medulla's geospatial-v1 module declares (`EarthquakeEvent`,
  `Aircraft`, `Vessel`, …); any other class refuses with exit 2 and writes
  nothing. The generated stream rolls up onto that class through its
  `ontology_class` hint in `connector_sources.py`, the package ontology holds
  only the connector's own sync-lifecycle bookkeeping (never a redeclared
  domain class), the contracts and prompts serve the class, and `plan.md`
  records the mapping with its binding contracts. Exclusive with `--wrap-mcp`,
  `--openapi` and `--spec-surface`.
- `--upstream-proxy`: add the provider's own MCP server as an optional upstream
  of an API connector. It is off until `<NAME>_UPSTREAM_PROXY` is true and
  `<NAME>_UPSTREAM_URL` is set; the API tools are always served. The SDK owns the
  routing.
- `--deploy-profile <yml>`: site values (registry, domain, namespace, secret
  store, CI include). The default profile names no real host.

Output is deterministic (no date, user or host name). `scaffold_connector.py` is the
only generator.

    example-mcp/
      pyproject.toml                 name, version (only here), one SDK dependency, the `test` extra, one entry point
      pytest.ini                     60-second timeout, testpaths, the `spec(row_id)` marker
      LICENSE                        MIT
      README.md                      title, badges, Overview, Tools table, Data sources, Installation, Configuration table, Specifications, Development, License
      AGENTS.md                      connector section + Release section (bump first, tag last)
      .pre-commit-config.yaml        the pipelines reference config (connector-standard, secrets, spec, dependency-readiness)
      .github/spec-dashboard.json    connector-owned source selection for the shared dashboard
      .github/workflows/connector.yml      the one CI caller: a byte copy of the pipelines `templates/workflows/connector.yml`
      docs/index.md                   minimal source for the Pages job of the connector pipeline (published on a `v*` tag)
      example_mcp/__init__.py        connector = Connector(api=Api, get_client=get_client, instructions=...)
      example_mcp/__main__.py        from scion_sdk import run; run()
      example_mcp/api_client.py      class Api: one public method per API operation
      example_mcp/auth.py            client_factory(url_env=, auth=, tls=, delegation=)
      example_mcp/connector_sources.py     SOURCES = (source_meta(tool=...), ...)
      example_mcp/connector_contracts.py   CONTRACTS, LINKS, LOCATIONS, ROLES (tool-use contracts, links, data locations, roles)
      example_mcp/prompts/*.json     fastmcp prompts (title, tags, meta)
      example_mcp/skills/<name>/SKILL.md       one connector operation skill
      example_mcp/skills/<fleet>-development/SKILL.md  repository development contract
      example_mcp/ontology/<domain>.ttl    classes extend an EG core class
      .specify/memory/constitution.md  inherits the organization constitution; connector articles
      specs/README.md  specs/<CONN-ID>/{spec,plan,requirements,research,tasks,test-spec,quickstart}.md, checklists/requirements.md (status computed, never committed)
      tests/test_api_client.py       tests of the connector's own client logic only

The scaffold writes only connector-owned delivery callers and content. It writes
exactly one workflow, `.github/workflows/connector.yml`; the old `pipeline.yml`,
`connector-pr.yml` and `pages.yml` are retired (PIPE-RELEASE-R018). The reusable
connector pipeline, Pages job, dashboard renderer, hook implementations, release jobs,
container files, attestations and shapes remain owned by `pipelines` or the SDK. Shared
theme assets are intentionally not generated; the pipeline takes them from `pipelines`.
Refresh `scripts/templates/connector.yml` by copying the pipelines template, never by
editing it. The generated spec is already thick (`research.md`, the Trigger, Outcome,
Refuses and Depends clauses of each row, the failure-mode matrix), so it passes the
pipelines readiness checks. Its `research.md` ends with `Reviewer: pending`: the scaffold
never claims a review, and a different agent must run `spec-red-team` and replace that
line. Until a scion-sdk release carries `RefusalError` (`SCION-CONNECTOR-CONTROL-R025.9`),
the generated id guard raises `ValueError` whose message starts with the contract code;
`TYPED_REFUSAL_SDK` in `scaffold_connector.py` switches it. Do not add
`mcp_server.py`, `_version.py`, `.bumpversion.cfg`, `docker/` files,
`certification.json`, a shapes file, `mcp_config.json`, `conftest.py`, `kg_ingest.py`
boilerplate or copies of SDK tests: the SDK and pipelines own them, and everything
the connector offers is served over MCP.

## How to build each part

1. **Tools: one per API operation.** Each HTTP method on each endpoint is one public
   method of `Api`; the SDK serves one tool per method, named `<prefix>_<method>`
   (`Connector(tool_prefix=...)` overrides the prefix). The verb in the method docstring
   (`GET /items/{id}: ...`) sets the annotations: GET is read-only, PUT and DELETE are
   idempotent, DELETE is destructive and asks the caller to confirm. Never condense
   operations into `action` or `params_json` dispatch tools. Tools that are not client
   methods go in `<pkg>/tools.py` as `register_<tag>_tools(mcp)`, or in
   `Connector(extra_registrations=...)`. Check the served count against the API
   operation count with `scripts/check_tool_parity.py`.
2. **Data sources: declared data.** `connector_sources.py` holds `SOURCES` built with
   `source_meta(tool=..., source_id=..., record_type=..., id_field=..., ontology_class=...,
   fields={...})`, plus optional `FIELD_SETS` and `SCHEMA_VERSION`. Use `for_each` on a
   source to fan out per parent record. The SDK builds the declaration with
   `load_declaration` and serves it as `connector://resources`. Write no manifest file
   and no `declaration()` function. Set `record_type` to the ontology class name.
3. **Ontology.** `ontology/<domain>.ttl` in the shared `:` namespace. Every class gets
   `rdfs:subClassOf` a medulla core class (the scaffold uses `:Concept`; narrow
   it when a core class fits) and an object property to a core class. Never
   `owl:imports` the core ontology. Shapes and attestations are generated at release.
   Check with `pipelines-hook connector-ontology-map graph-check`.
4. **Tool-use contracts, links and data locations.** `connector_contracts.py` holds
   `CONTRACTS` (`ToolUseContract(task=..., steps=(ToolStep(tool=..., params=..., result=...,
   refusals=(Refusal(code=..., when=...),)), ...))`), `LINKS` (`SurfaceLink(task=..., tools=...,
   prompts=..., skills=...)`) and `LOCATIONS` (`DataLocation(name=..., holds=..., instance=...,
   read_tool=...)`), all from `scion_sdk.surface_contracts`. Name only served tools, prompts and
   skills, and only ontology classes the connector declares. Write every argument as a literal,
   so the pipelines `connector-surface-audit` gate reads it statically. The SDK renders the
   declarations as the `contracts.ttl` ontology resource and checks them with
   its `surface_complete` conformance check. A wrapped upstream adds the file once a read is mapped.
5. **Prompts and skills.** Prompts are `prompts/<name>.json`, served as fastmcp prompts
   with title (`identity.role`), tags and `_meta` (role, topic, version, `serves`).
   Skills are `skills/<name>/SKILL.md` directories served by the SDK skills provider.
6. **Use SDK components, never your own.** Auth, TLS, delegation and credential
   rotation: `client_factory` with one declaration (`Bearer`, `ApiKey`, `Basic`,
   `ClientCredentials`, `RefreshToken`, `SessionLogin`, `NoAuth`). Paging:
   `PaginationIterator`. Limits: `RateLimiter`. GraphQL: `GraphQLClient`
   (`scion-sdk[graphql]`). Vector search: the SDK `vector` extra. Optional
   dependencies are SDK extras only. Do not pin `requests`, `httpx` or `gql`.
7. **Server.** The `scion_sdk.connector` entry point
   (`<fleet> = "<pkg>:connector"`) and the console script
   `<fleet> = "scion_sdk.cli:serve"` start the server: health route,
   middleware, transports, content, metadata version. Write no server bootstrap.
8. **Tests.** Write tests of your own client logic only. The SDK pytest plugin
   generates the fleet-name, content, ontology, source, startup and version tests in
   any environment that installs the SDK. Copy none of them; add no `conftest.py`.
9. **Version and release.** The version lives in `pyproject.toml` only; read it with
   `importlib.metadata`. Pipelines bumps it, renders the container files, and
   generates the ontology shapes at build time. The shared workflows publish to PyPI
   and Docker Hub.
   Check a new connector with `connector-name --strict`, the `connector-standard` file
   check and `connector-ontology-map graph-check` before the first push.

<!-- spec:begin -->
## Goal

Build or update an SDK-only MCP connector package: it depends on scion-sdk alone (never the agent control plane) and follows shared pipelines standards.

## Steps

1. Scaffold the project with `python3 scripts/scaffold_connector.py example-mcp --output-dir /path/to/output`.
   - Run: `python3 scripts/scaffold_connector.py example-mcp --output-dir /path/to/output`
   - Verify: `ls /path/to/output/example-mcp` lists `pyproject.toml`, `example_mcp/` and `specs/`.
2. Write one public `Api` method per API operation in `example_mcp/api_client.py` and declare data sources in `example_mcp/connector_sources.py`.
   - Run: `Api`
   - Verify: `python3 scripts/check_tool_parity.py /path/to/output/example-mcp --package example_mcp` reports the served tool count equal to the API operation count.
3. Add the ontology, contracts, prompts and skills (parts 3 to 5 below).
   - Run: `pipelines-hook connector-ontology-map graph-check`
   - Verify: `pipelines-hook connector-ontology-map graph-check` passes for the new `ontology/<domain>.ttl`.
4. Run the contract check with `python3 scripts/check_connector_contract.py /path/to/output/example-mcp --package example_mcp`.
   - Run: `python3 scripts/check_connector_contract.py /path/to/output/example-mcp --package example_mcp`
   - Verify: It exits 0 with no import of, or dependency on, the retired control-plane package.
5. Run the repository gates with `pre-commit run --all-files` and `connector-name --strict`.
   - Run: `pre-commit run --all-files`
   - Verify: Every hook passes before the first push, and report any unavailable check accurately.

## Outputs

- Every hook passes before the first push, and report any unavailable check accurately.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `ls /path/to/output/example-mcp` lists `pyproject.toml`, `example_mcp/` and `specs/` | Remove the import and dependency and use the `scion_sdk` equivalent, leaving `scion-sdk[mcp]` as the one SDK dependency |
| Step 2 fails | The check did not hold: `python3 scripts/check_tool_parity.py /path/to/output/example-mcp --package example_mcp` reports the served tool count equal to the API operation count | Add one public `Api` method per missing endpoint and remove any `action` or `params_json` dispatch tool, then re-run the parity script |
| Step 3 fails | The check did not hold: `pipelines-hook connector-ontology-map graph-check` passes for the new `ontology/<domain>.ttl` | Add `rdfs:subClassOf :Concept` (or a narrower core class) to each class and remove the `owl:imports` line |
| Step 4 fails | The check did not hold: It exits 0 with no import of, or dependency on, the retired control-plane package | Remove the import and dependency and use the `scion_sdk` equivalent, leaving `scion-sdk[mcp]` as the one SDK dependency |
| Step 5 fails | The check did not hold: Every hook passes before the first push, and report any unavailable check accurately | Remove the import and dependency and use the `scion_sdk` equivalent, leaving `scion-sdk[mcp]` as the one SDK dependency |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `check_tool_parity.py` reports a tool count mismatch | An operation is missing from `Api` or tools were condensed into dispatch tools | Add one public `Api` method per missing endpoint and remove any `action` or `params_json` dispatch tool, then re-run the parity script |
| `check_connector_contract.py` rejects an import | The control-plane package is imported or declared in `pyproject.toml` | Remove the import and dependency and use the `scion_sdk` equivalent, leaving `scion-sdk[mcp]` as the one SDK dependency |
| `graph-check` fails on the ontology | A class lacks `rdfs:subClassOf` a core class or `owl:imports` the core ontology | Add `rdfs:subClassOf :Concept` (or a narrower core class) to each class and remove the `owl:imports` line |
| Scaffold writes unwanted boilerplate | Files like `mcp_server.py` or `conftest.py` were added by hand | Delete them: the SDK and pipelines own those files and serve everything over MCP |

## Contracts

- Preserve 100% of the supported source operation catalog across API and MCP surfaces.
  Require deterministic inventory, schema and dispatch parity; distinguish mocked
  transport coverage from live endpoint checks. Do not replace a full integration
  with placeholder or selected operations.
- Keep vendor requests and pagination in the API client. MCP tools validate inputs and
  use SDK registration; they do not bypass authorization or effect controls.
- Use typed SDK ingestion. Source adapters and write-back ports require their
  applicable conformance checks.
- Preserve user scope, authorization and credential-reference boundaries.
  Scaffolding does not authorize external writes, deployment, credential creation,
  publication or changes to live services.
- Keep generated files environment-neutral. Never generate credentials, private
  endpoints, personal identities, a committed .env or a TLS-verification bypass.

## Load the relevant reference

- Backend contracts (`reference/backend_contracts.md`): API schemas, authentication,
  pagination and errors; CLI argument vectors, execution bounds and proof cases.
- Connector contracts (`reference/connector_contracts.md`): SDK ownership, manifests,
  ingestion/effects, packaging, quality gates and source authorities.
- Python server (`reference/python_mcp_server.md`): factory, tools and explicit content.
- Context helpers (`reference/ctx_helpers.md`): confirmation, progress and safe logging.
- File parity (`PARITY_MANIFEST.md`): the generated tree and who owns every other file.
- Documentation readiness (`DOCUMENTATION_STANDARD_VNEXT.md`): bounded source-only
  discovery, ownership manifests, public docs and served-surface checks.
- MCP design (`reference/mcp_best_practices.md`): tool boundaries and transport choices.
- OpenAPI and publication (`reference/openapi_bootstrap.md`): provider conversion and
  publishing a validated local tree to a new normal GitHub repository.
- OpenAPI readiness (`reference/openapi_readiness.md`): named discovery budgets and
  hash-bound provider evidence; separate from transport and live acceptance.
- Evaluation (`reference/evaluation.md`): optional read-only task evaluation with the
  existing model harness; it does not replace static and contract checks.

## Completion evidence

Validate frontmatter and local links, generator rerun behavior and a small isolated
generated project. Check Python syntax, metadata, explicit content/tool registration,
schema/manifest agreement and applicable source/effect contracts without live calls.
Run `scripts/check_connector_contract.py <root> --package <pkg>` (it rejects any
import of, or dependency on, the retired control-plane package). Run normal
lint and pre-commit gates in an existing environment; report unavailable checks
accurately. Do not install native toolchains or broaden dependencies for unrelated
checks.

For reproducible output, pass `--generation-date YYYY-MM-DD` or set `SOURCE_DATE_EPOCH` (UTC Unix seconds). The explicit date wins; otherwise generation uses today's UTC date. Generation dates never establish delivery or release evidence.
