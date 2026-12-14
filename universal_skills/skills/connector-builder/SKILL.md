---
name: connector-builder
description: >-
  Build or update an SDK-only MCP connector package: it depends on scion-sdk
  alone (never the agent control plane) and follows shared pipelines standards.
  Use when wrapping REST or GraphQL APIs from schemas or documentation,
  exposing a CLI through MCP, generating one connector from a brief, or
  updating connector registration, ingestion contracts and repository
  scaffolding.
license: MIT
metadata:
  spec_digest: 'cbc938934c0f4ba92b8c2f105ccc1821376177f94379a3a809d197a632a18514'
  version: '1.9.0'
  author: Knuckles-Team
  domain: agent-tools
  skill_type: skill
  tags: [mcp, development, protocol, tools, api, cli]
---

# Connector Builder

Build one MCP-only connector package on the SDK's components. A connector
depends on `scion-sdk[mcp]>=0.17.0,<0.18` and nothing else from the agent
ecosystem: no agent server, no LLM client, no provider entry points. The
connector holds only what is specific to one external system; the SDK and the
shared pipelines own the rest. The input is one brief; `scaffold_connector.py`
generates the whole repository from it with zero hand edits. The part-by-part
build rules and the rationale live in `reference/connector_build.md`.

Use current main revisions of
[scion-sdk](https://github.com/Knuckles-Team/scion-sdk) and
[pipelines](https://github.com/Knuckles-Team/pipelines) as the authority.
Record the revisions you read.

## The brief

One YAML document is the whole input: the creative `name` (the fleet name is
`<creative-name>-connector`, PIPE-CONNSPEC-R192), a `summary`, a `description` (the
package description: one sentence, one line, ending in a full stop, saying what
the connector reaches, with no quotation mark), the `kind`
(`rest`, `cli` or `mixed` — both recipe blocks, R030), the recipe block (`upstreams:` for REST, `cli:` for a CLI)
and the fleet `joins:` — at least three joins, at least two distinct other
fleet connectors, every record class joined, every join property ranging onto
a declared core class. The schema validates it; every violation refuses with
a stable refusal code naming the schema path, and a refused brief writes
nothing.

Before the brief renders, the overlap search reads the workspace manifest
(`--workspace`) and the core catalog: when an existing connector already
serves one of the brief's record classes or already covers the creative
domain, generation refuses with `OVERLAP_COVERED`, naming the covering
connector and offering the extension path — extend that connector instead of
scaffolding a new repository (owner rule: fewest connectors). A manifest that
does not load refuses with `OVERLAP_UNAVAILABLE`: the search refuses to
guess. Generic core classes (`Concept`, `Event`, `Observation`, …) are no
overlap signal: every connector may roll up onto them.

An upstream may declare typed record `sources:` (R020.16, R020.17). Each source
names its `record` class, the `list_operation` that lists the records, the
`id_field` (a key of `fields`; the source emits its response path, R035), the `fields` map from record field to response path and the
`records_path` of the list; an operation's optional `response` schema checks
every path, and a path the schema lacks refuses. A source with `instances:`
(one per jurisdiction, each with a `name` and optionally its own
`base_url_env`) repeats once per instance as `<prefix>_<record>_<instance>`.

```yaml
    sources:
      - record: {class: ParcelRecord, parent: Observation}
        list_operation: list_parcels
        id_field: parcel_id
        fields: {parcel_id: pin, zoning: attributes.zone}
        records_path: data
        instances: [{name: county_a}, {name: county_b, base_url_env: COUNTY_B_URL}]
```

A source, or a CLI vector, may declare `edges:` (R046): each names a link
`contract`, the `role` the record takes (`anchor`, `peer` or `reference`), a
`target` (a dotted field path, or a list-entry selector such as
`env[name=ID].value`) and an optional `key_namespace`. The builder checks the
contract, the role and the record class against scion-sdk's link registry and
refuses with `LINK_CONTRACT_UNKNOWN`, `LINK_ROLE_CLASS_MISMATCH` or
`LINK_EDGE_TARGET_INVALID`; the source renders `edges=[...]`.

An operation may also declare `fixed` constants (query parameters on a GET or
HEAD, body fields otherwise), a `content_type` of `text/csv` (decoded into typed
rows by its `columns` map of `int`, `float`, `bool` or `str`) or `text/plain`
(returned as `text`), and `guards:` — a numeric range (`min`, `max`), an enum
(`enum`) or a bounding-box area limit (`bbox_max_area`) on one argument — that
refuse with `INVALID_ARGUMENT` before any request (R024, R027, R028). Tool names
follow the SDK: a prefix an operation name already starts with is not doubled
(R026).

A CSV operation whose reply has prose around the table declares
`header: {skip: N}` or `{match: "<regex>"}` plus an optional `stop: "<regex>"`; a body
without the header refuses (R033). A CLI recipe declares one `command`, or named `binaries:` (each a `command` and
an optional `command_env`) with each vector naming its `binary`; a vector's
`report` (`junit`, or `json` with `cases`, `name` and `status`) makes a test runner
return one `pass`/`fail`/`error`/`skipped` verdict per case, read from the
report file only (R029).

A complete `kind: rest` brief:

```yaml
name: geo-alerts
summary: Public seismic and weather alerts over MCP.
description: Reads public seismic and weather alerts from one open alerts service.
kind: rest
upstreams:
  - prefix: quake
    auth: none
    record: {class: QuakeAlert, parent: Event}
    operations:
      - name: get_alert
        method: GET
        path: /alerts/{alert_id}
        summary: Read one alert
      - name: list_alerts
        method: GET
        path: /alerts
        summary: List the alerts
        query: [region:string]
joins:
  - question: Which alerts were observed by which stations?
    connectors: [quake-track, sky-audit]
    keys: the alert identifier and the station identifier
    owl: observedBy joins QuakeAlert onto core:Observation
    shacl: every alert is observed by at least one station
    uql: MATCH (a:QuakeAlert)-[:observedBy]->(o:Observation) RETURN a.id, o.id
    properties:
      - {name: observedBy, domain: QuakeAlert, range: Observation}
  - question: Which alerts concern which regions?
    connectors: [quake-track, tide-gauge]
    keys: the alert identifier and the region identifier
    owl: concernsRegion joins QuakeAlert onto core:Region
    shacl: every alert names the region it concerns
    uql: MATCH (a:QuakeAlert)-[:concernsRegion]->(r:Region) RETURN a.id, r.id
    properties:
      - {name: concernsRegion, domain: QuakeAlert, range: Region}
  - question: Which documents describe which alerts?
    connectors: [sky-audit, tide-gauge]
    keys: the document identifier and the alert identifier
    owl: describedBy joins QuakeAlert onto core:Document
    shacl: every document describes the alert it documents
    uql: MATCH (d:Document)-[:describedBy]->(a:QuakeAlert) RETURN d.id, a.id
    properties:
      - {name: describedBy, domain: QuakeAlert, range: Document}
```

A `kind: cli` brief keeps the same shape and replaces the recipe block with
`cli:` — one bounded, sandboxed vector per argument list:

```yaml
name: ngspice-batch
summary: Ngspice batch simulation vectors over MCP.
description: Runs bounded ngspice batch simulations and lists model cards.
kind: cli
cli:
  command: ngspice
  timeout: 30
  vectors:
    - name: run_batch
      arguments: [circuit, output]
      args: ["-c", "{circuit}", "-o", "{output}"]
      artifacts: ["*.raw"]
      record: {class: SimulationRun, parent: Artifact}
```

with the same `joins:` block as above. The generated tests drive
`httpx.MockTransport` (REST) or a fake executable (CLI) and assert the
operations, the bounds and the refusals; the ontology test asserts every join
property exists with a core range.

## The five commands

1. **Check the name.** `python3 scripts/scaffold_connector.py --check-name <creative-name>-connector`
   — exit 0 when the name is free, 1 when a registry or organization repository
   already holds it, 2 when a lookup cannot complete (`NAME_LOOKUP_OFFLINE`)
   or the name breaks the rule. Never generate on a lookup that cannot
   complete.
2. **Generate from the brief.**
   `python3 scripts/scaffold_connector.py --brief brief.yml --workspace workspace.yml --output-dir /path/to/output`
   — writes the whole repository (code, tests, specs, gates and content) with
   zero hand edits, then runs `uv lock` in the generated repository and
   validates it (`LOCK_*` refuse an absent, stale or unbuildable lock; the
   pipeline installs with `uv sync --frozen`). `--check-lock <repo>` re-runs
   that validation. `--catalog` optionally names the core catalog document
   instead of the shipped SDK's. A refusal (`BRIEF_*`, `NAME_*`,
   `PARENT_UNDECLARED`, `ONTOLOGY_PARSE`, `ORPHAN_CLASS`,
   `BRIEF_CONTRACTS_OVER_CAP`, `OVERLAP_*`) names the cause and writes
   nothing.
   **Regenerate a published connector.** Every generated repository commits its
   brief at `connector/brief.yml` (R023). `scaffold_connector.py --regenerate
   /path/to/<fleet>` renders that brief (or the one `--brief` names) and
   `--check-regenerate /path/to/<fleet>` refuses a tree that differs from it
   (`REGENERATE_DRIFT`; the pipeline gate). Regeneration renders the brief into the existing checkout
   of a repository the organization holds (it skips the name and overlap
   lookups and instead refuses a checkout that is not the fleet's, or a name the
   organization does not hold). It removes the generated files the brief no longer
   renders (the list is `connector/generated.json`; hand-filed files are never
   removed, R036), writes `data-model.md` (R037) and is idempotent, and the generator owns only
   the spec rows it generates: in `specs/` it refreshes the rows the brief
   renders and keeps every row filed by hand after generation, never dropping
   one (R020.19).
3. **Check the generated name.**
   `python3 -m pipelines_hooks.cli connector-name --root /path/to/output/<fleet> --strict`
   — the fleet naming rule on the written tree.
4. **Check the ontology graph.** `pipelines-hook connector-ontology-map graph-check`
   — every record class carries its declared catalog parent and the pack never
   `owl:imports` the core ontology.
5. **Run the gates.** `pre-commit run --all-files` in the generated
   repository — every hook passes before the first push; report any
   unavailable check accurately.

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `--check-name` exits 2 | A lookup could not complete or the name is not `<creative-name>-connector` | Fix the name; never generate on a lookup that cannot complete (`NAME_LOOKUP_OFFLINE`) |
| `--brief` refuses with `BRIEF_*` | The brief violates the schema; the refusal names the schema path | Fix the named path and regenerate; a refused brief writes nothing |
| `--brief` refuses with `PARENT_UNDECLARED` | The record parent is not in the declared catalog of the pinned medulla release | Name a parent the catalog declares, or pass the full core IRI; never add a hand-written class list |
| `--brief` refuses with `ONTOLOGY_PARSE` or `ORPHAN_CLASS` | A generated ontology does not parse or a class has no path to a declared class | The generator renders both from the brief; re-run, and report the renderer bug with the refusal text |
| `--brief` refuses with `BRIEF_CONTRACTS_OVER_CAP` | The aggregated contracts module exceeds the 300-line KISS cap | Split the brief into two connectors; the aggregator is one module |
| `--brief` refuses with `OVERLAP_COVERED` | An existing connector of the workspace manifest already serves the record classes or covers the creative domain | Extend the connector the refusal names — add the operations, sources and records there — instead of scaffolding a new repository (owner rule: fewest connectors) |
| `--brief` refuses with `OVERLAP_UNAVAILABLE` | `--workspace` was not passed or the manifest does not load | The search refuses to guess; pass a manifest that loads, or repair the manifest |
| `check_tool_parity.py` reports a tool count mismatch | An operation is missing from `Api` or tools were condensed into dispatch tools | Add one public `Api` method per missing operation and remove any `action` or `params_json` dispatch tool, then re-run the parity script |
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
- Keep generated files environment-neutral. Never generate credentials,
  private endpoints, personal identities, a committed .env or a
  TLS-verification bypass.

## Load the relevant reference

- Brief rationale (`reference/connector_build.md`): what every part of the
  generated tree is, who owns it and how the tree stays inside the fleet
  rules.
- Backend contracts (`reference/backend_contracts.md`): API schemas,
  authentication, pagination and errors; CLI argument vectors, execution
  bounds and proof cases.
- Connector contracts (`reference/connector_contracts.md`): SDK ownership,
  manifests, ingestion/effects, packaging, quality gates and source
  authorities.
- Python server (`reference/python_mcp_server.md`): factory, tools and
  explicit content.
- Context helpers (`reference/ctx_helpers.md`): confirmation, progress and
  safe logging.
- File parity (`PARITY_MANIFEST.md`): the generated tree and who owns every
  other file.
- Documentation readiness (`DOCUMENTATION_STANDARD_VNEXT.md`): bounded
  source-only discovery, ownership manifests, public docs and served-surface
  checks.
- MCP design (`reference/mcp_best_practices.md`): tool boundaries and
  transport choices.
- OpenAPI and publication (`reference/openapi_bootstrap.md`): provider
  conversion and publishing a validated local tree to a new normal GitHub
  repository.
- OpenAPI readiness (`reference/openapi_readiness.md`): named discovery
  budgets and hash-bound provider evidence; separate from transport and live
  acceptance.
- Evaluation (`reference/evaluation.md`): optional read-only task evaluation
  with the existing model harness; it does not replace static and contract
  checks.

## Completion evidence

Validate frontmatter and local links, generator rerun behavior and a small
isolated generated project. Check Python syntax, metadata, explicit
content/tool registration, schema/manifest agreement and applicable
source/effect contracts without live calls. Run
`scripts/check_connector_contract.py <root> --package <pkg>` (it rejects any
import of, or dependency on, the retired control-plane package). Run normal
lint and pre-commit gates in an existing environment; report unavailable
checks accurately. Do not install native toolchains or broaden dependencies
for unrelated checks.

<!-- spec:begin -->
## Goal

Build or update an SDK-only MCP connector package: it depends on scion-sdk alone (never the agent control plane) and follows shared pipelines standards.

## Steps

1. Check that the creative fleet name `<creative-name>-connector` is free against the package index and the organization repositories.
   - Run: `python3 scripts/scaffold_connector.py --check-name geo-alerts-connector`
   - Verify: It exits 0 (free); exit 1 names the taken registry or repository and exit 2 reports a lookup that cannot complete.
2. Write the brief (`name`, `summary`, `description`, `kind`, the recipe block and the `joins`) and generate the whole repository from it.
   - Run: `python3 scripts/scaffold_connector.py --brief brief.yml --workspace workspace.yml --output-dir /path/to/output`
   - Verify: `ls /path/to/output` lists the generated `<fleet>` repository with `pyproject.toml`, `uv.lock`, the package and `specs/`.
3. Check the generated repository name with the fleet naming rule.
   - Run: `python3 -m pipelines_hooks.cli connector-name --root /path/to/output/<fleet> --strict`
   - Verify: It exits 0 for the `<creative-name>-connector` fleet name.
4. Check the generated ontology graph.
   - Run: `pipelines-hook connector-ontology-map graph-check`
   - Verify: Every record class carries a declared catalog parent and the pack does not `owl:imports` the core ontology.
5. Run the repository gates.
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
| Step 1 fails | The check did not hold: It exits 0 (free); exit 1 names the taken registry or repository and exit 2 reports a lookup that cannot complete | Choose a creative name that no package index entry or organization repository holds; never generate on a lookup that cannot complete (`NAME_LOOKUP_OFFLINE`) |
| Step 2 fails | The check did not hold: `ls /path/to/output` lists the generated `<fleet>` repository with `pyproject.toml`, `uv.lock`, the package and `specs/` | Fix the refusal the generator names (`BRIEF_*`, `PARENT_UNDECLARED`, `OVERLAP_*`, `LOCK_*`) at the path it cites; a refused brief writes nothing, and `OVERLAP_COVERED` names the connector to extend instead |
| Step 3 fails | The check did not hold: It exits 0 for the `<creative-name>-connector` fleet name | Rename the brief `name` to the creative name the rule requires and regenerate; never hand-edit the generated names |
| Step 4 fails | The check did not hold: Every record class carries a declared catalog parent and the pack does not `owl:imports` the core ontology | Name a parent the declared catalog holds in the brief record block and regenerate; never add a hand-written class list |
| Step 5 fails | The check did not hold: Every hook passes before the first push, and report any unavailable check accurately | Fix the file and line the failing hook names and re-run the hooks; never bypass a hook with `SKIP=` or `--no-verify` |
<!-- spec:end -->
