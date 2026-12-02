---
name: mcp-builder
domain: agent-tools
skill_type: skill
description: >-
  Build or update an SDK-only MCP connector package: it depends on
  scion-sdk alone (never the agent control plane) and follows shared
  pipelines standards. Use when wrapping REST or GraphQL APIs from schemas or
  documentation, exposing a CLI through MCP, or updating connector registration,
  package content, ingestion contracts, and repository scaffolding.
license: MIT
tags: [mcp, development, protocol, tools, api, cli]
metadata:
  spec_digest: 'bcc81d08274efb7276b4fbb418bde97685e487936d00af103e712339553efebf'
  version: '1.7.0'
  author: Knuckles-Team
---

# MCP Builder

Build one MCP-only connector package on the SDK's components. A connector depends on
`scion-sdk[mcp]>=0.13.0,<0.14` and nothing else from the agent ecosystem: no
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
- `--openapi <spec>`: record the OpenAPI source of the `Api` operations.
- `--deploy-profile <yml>`: site values (registry, domain, namespace, secret
  store, CI include). The default profile names no real host.

Output is deterministic (no date, user or host name). `scaffold_connector.py` is the
only generator.

    example-mcp/
      pyproject.toml                 name, version (only here), one SDK dependency, one entry point
      README.md   AGENTS.md          connector section + Release section (bump first, tag last)
      .pre-commit-config.yaml        the pipelines reference config (connector-standard, secrets, spec, dependency-readiness)
      .github/spec-dashboard.json    connector-owned source selection for the shared dashboard
      .github/workflows/pipeline.yml       python_pipeline (connector) + container_pipeline (render_connector)
      .github/workflows/connector-pr.yml   shared PR gates
      .github/workflows/pages.yml          dashboard Pages caller + workflow_dispatch (theme opt-in after canonical sync)
      pages/index.md                  minimal source for the shared Pages workflow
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
      specs/README.md  specs/<CONN-ID>/{spec,plan,requirements,tasks,test-spec}.md (status computed, never committed)
      tests/test_api_client.py       tests of the connector's own client logic only

The scaffold writes only connector-owned delivery callers and content. The reusable
Pages workflow, dashboard renderer, hook implementations, release jobs, container
files, attestations and shapes remain owned by `pipelines` or the SDK. Shared theme
assets are intentionally not generated: the Pages caller leaves `shared_theme_enabled`
off until a pinned pipelines checkout generates the canonical files with
`scripts/sync_mkdocs_theme.py sync`. Do not add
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

## Steps

1. Scaffold the project with `python3 scripts/scaffold_connector.py example-mcp --output-dir /path/to/output`.
   Verify that `ls /path/to/output/example-mcp` lists `pyproject.toml`, `example_mcp/` and `specs/`.
2. Write one public `Api` method per API operation in `example_mcp/api_client.py` and declare data sources in `example_mcp/connector_sources.py`.
   Verify that `python3 scripts/check_tool_parity.py /path/to/output/example-mcp --package example_mcp` reports the served tool count equal to the API operation count.
3. Add the ontology, contracts, prompts and skills (parts 3 to 5 below).
   Verify that `pipelines-hook connector-ontology-map graph-check` passes for the new `ontology/<domain>.ttl`.
4. Run the contract check with `python3 scripts/check_connector_contract.py /path/to/output/example-mcp --package example_mcp`.
   Verify that it exits 0 with no import of, or dependency on, the retired control-plane package.
5. Run the repository gates with `pre-commit run --all-files` and `connector-name --strict`.
   Verify that every hook passes before the first push, and report any unavailable check accurately.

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

<!-- spec:begin -->
## Goal

The mcp-builder scaffold builds connectors on SDK components

## Steps

1. Initialize mcp-builder
   - Run: `mcp-builder.setup`
   - Verify: All inputs available
2. Execute mcp-builder
   - Run: `mcp-builder.execute`
   - Verify: Output produced
3. Verify mcp-builder results
   - Run: `mcp-builder.verify`
   - Verify: Success criteria met

## Outputs

- Results from mcp-builder execution

## Tool actions

Required:
- `mcp_server`
- `mcp_config`
- `mcp_best_practices`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
<!-- spec:end -->
