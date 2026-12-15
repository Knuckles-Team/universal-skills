"""The requirement rows and spec files of each generated connector variant (US-CONNECTOR-BUILDER-R017.5).

`spec_files` returns the whole `specs/<fleet>/` directory for the plain, the
OpenAPI or recorded-surface, the geospatial and the wrapped-upstream variants.
It reads the generated files for the `file:line` citations of `research.md`, so
every citation points at a real line of the tree it ships with.
"""

from __future__ import annotations

from scaffold_spec import Row, line_of, plan, requirements, research, spec, tasks, test_spec

NA_STATE = "n/a: the tool holds no state"
NA_SDK_HTTP = "n/a: the SDK client owns the HTTP dependency"
NA_SDK_TIMEOUT = "n/a: the SDK client owns the timeout and the retries"
NA_AUTHZ = "n/a: the SDK client sends the declared credential and the provider enforces access"
NA_STORE = "n/a: the tool holds no stored data"

CHECKLIST = """# {sid} — Requirements quality checklist

Fill this before landing. Check an item only when the spec text satisfies it; an unchecked item blocks landing.
The scaffold checks these items for the generated sample spec only (the generator tests assert each one);
re-check them when you replace the sample operations.

## Content quality

- [x] No implementation detail leaks into the user stories
- [x] Every story states a user, an outcome and a reason
- [x] Every mandatory section is complete

## Requirement completeness

- [x] No `[NEEDS CLARIFICATION: ...]` marker remains
- [x] Each row is testable and unambiguous
- [x] Each `SC-` criterion is measurable and technology-agnostic
- [x] Acceptance scenarios cover each story
- [x] Edge cases are listed
- [x] Scope is bounded and dependencies are named by row ID
- [x] Assumptions are listed

## Readiness

- [x] Every row has a task line and a bound test or a test-spec entry
- [x] Each story can be delivered and proven on its own
"""


def plain_rows(n: dict[str, str], guard: bool, geo: str | None = None) -> list[Row]:
    """The rows of an API connector: one tool per operation, the typed refusal of an empty id, and the geospatial mapping."""
    pkg = n["pkg"]
    rows = [
        Row(
            "R001",
            "One tool per operation",
            f"The connector must register each {n['Display']} API operation as its own tool: one public method of `Api`, one served tool named `<prefix>_<method>`.",
            f"the SDK `Connector` in `{pkg}/__init__.py` serves each public method of `{pkg}/api_client.py` as a tool.",
            f"one `Api` method per operation in `{pkg}/api_client.py`; the SDK `client_factory` in `{pkg}/auth.py` owns transport, authentication and TLS.",
            f"When a caller invokes a served {n['Display']} tool.",
            "The tool sends its one HTTP request through the SDK client and returns the decoded body.",
            (),
            (),
            ("tests/test_api_client.py::test_each_operation_calls_its_endpoint",),
            (
                "@R002 (an empty id refuses before any request)" if guard else "n/a: the sample operations validate nothing beyond their typed signature",
                NA_SDK_HTTP,
                NA_STATE,
                "n/a: one request returns one reply",
                "n/a: the SDK client owns retries and each tool call is independent",
                NA_SDK_TIMEOUT,
                NA_AUTHZ,
                NA_STORE,
            ),
        )
    ]
    if guard:
        rows.append(
            Row(
                "R002",
                "An empty id refuses with a typed code",
                f"A tool that takes an id must refuse an empty id with the code `NOT_FOUND` that `{pkg}/connector_contracts.py` declares, before any request: the guard raises the SDK `RefusalError` with the reason `NOT_FOUND`, which the SDK serves as an MCP error that carries the code.",
                f"a served tool that takes an id calls `{pkg}/api_client.py` through the `_require_id` guard.",
                f"the one `_require_id` helper in `{pkg}/api_client.py` and the `Refusal` of the contract in `{pkg}/connector_contracts.py`; no second check.",
                "When a caller invokes a tool with an empty id.",
                "The call refuses with `NOT_FOUND` before any request is sent.",
                ("NOT_FOUND",),
                ("R001",),
                ("tests/test_api_client.py::test_an_empty_id_refuses_with_not_found",),
                (
                    "@self (an empty id refuses)",
                    "@R001 (the guard sits in front of the tool request)",
                    NA_STATE,
                    "n/a: the guard runs before any request, so nothing is half done",
                    "n/a: the guard is a pure check and every call repeats it",
                    "n/a: the guard does no I/O",
                    "n/a: the guard reads no credential",
                    "n/a: the guard holds no stored data",
                ),
            )
        )
    if geo:
        rows += _geo_rows(n, geo)
    return rows


def _geo_rows(n: dict[str, str], geo: str) -> list[Row]:
    """The rows of the geospatial recipe (US-CONNECTOR-BUILDER-R016)."""
    pkg = n["pkg"]
    return [
        Row(
            "R003",
            f"The stream maps onto :{geo}",
            f"The declared source `{n['short_snake']}_items` maps each record onto the medulla geospatial-v1 `{geo}` class (`MEDULLA-GEOSPATIAL-R001`) through its `ontology_class` hint. The connector never redeclares the class.",
            f"the SDK `load_declaration` reads `SOURCES` from `{pkg}/connector_sources.py` for an ingest sweep.",
            f"one `source_meta` entry in `{pkg}/connector_sources.py` whose `ontology_class` is `{geo}`; bounded sweeps and receipts are the SDK lifecycle (`SCION-SOURCE-INGEST-R018`).",
            "When the SDK loads the declared sources for an ingest sweep.",
            f"The declared source names the geospatial-v1 class `{geo}` in its `ontology_class` hint.",
            (),
            ("R001",),
            ("tests/test_api_client.py::test_the_declared_source_maps_onto_the_geospatial_class",),
            (
                "n/a: the declaration is static data",
                "@R001 (the source reads through the item tool)",
                "n/a: the SDK source lifecycle owns sweeps",
                "n/a: the SDK source lifecycle owns receipts and checkpoints",
                "n/a: the SDK source lifecycle owns replay",
                "n/a: the SDK source lifecycle bounds each sweep",
                "n/a: the source reads through the tool with the declared credential",
                "n/a: the declaration is static data and the engine owns retention",
            ),
        ),
        Row(
            "R004",
            "The ontology holds bookkeeping only",
            f"The package ontology must declare the sync-lifecycle class only and never redeclare `{geo}` or another geospatial domain class.",
            f"the SDK serves `{pkg}/ontology/{n['short']}.ttl` as an ontology resource.",
            "one `SyncRun` class under `core:Event`; the domain class comes from the geospatial-v1 module through the source hint.",
            "When the SDK serves the connector ontology.",
            f"The ontology declares the sync-lifecycle class and no geospatial domain class.",
            (),
            ("R003",),
            ("tests/test_api_client.py::test_the_ontology_declares_only_sync_bookkeeping",),
            (
                "n/a: the ontology file takes no input",
                "@R003 (the domain class comes from the source hint)",
                "n/a: the ontology file is static",
                "n/a: the ontology file loads whole",
                "n/a: the ontology file is static",
                "n/a: no I/O beyond a file read",
                "n/a: the ontology holds no credential or data",
                "@self (a domain class in this file fails the test)",
            ),
        ),
    ]


def brief_rows(
    n: dict[str, str],
    guard: bool,
    joins: int,
    upstreams: int,
    cli: bool = False,
    authed: bool = False,
    reported: bool = False,
    json_stdout: bool = False,
    cli_section: bool = False,
) -> list[Row]:
    """The rows of a brief-generated connector (US-CONNECTOR-BUILDER-R020): the operations, the refusals and the fleet joins.

    `guard` is the parameter guard the tree renders: the empty-id guard of a REST operation
    with a path parameter, the empty-argument guard of a CLI vector with arguments. `authed`
    names whether any upstream declares auth (its steps then declare `AUTH_FAILED` too). `reported`
    names whether any CLI vector declares a structured report (its step then declares `REPORT_INVALID`);
    `json_stdout` names whether any CLI vector parses its stdout as JSON (US-CONNECTOR-BUILDER-R047:
    its step then declares `OUTPUT_INVALID` and its result carries the parsed document);
    `cli_section` names a mixed connector, whose REST row also states the codes of its CLI section.
    """
    pkg = n["pkg"]
    if cli:
        rows_intro = Row(
            "R001",
            "One tool per vector",
            f"The connector must register each brief vector as its own tool: one public method of the one client class in `{pkg}/api_client.py`, one served tool named `{n['short_snake']}_<vector>`.",
            f"the SDK `Connector` in `{pkg}/__init__.py` serves each public method of `{pkg}/api_client.py` as a tool under the `{n['short_snake']}` prefix.",
            f"one bounded, sandboxed method per vector in `{pkg}/api_client.py`; the run bound is the `{n['_timeout_env']}` setting.",
            f"When a caller invokes a served {n['Display']} tool.",
            "The run is bounded by the timeout setting, sandboxed, and returns its exit code, stdout and artifacts"
            + (", and the parsed JSON document under `data` when the vector declares `format: json`" if json_stdout else "")
            + ".",
            (),
            (),
            ("tests/test_api_client.py::test_each_operation_calls_its_endpoint",),
            (
                "@R002 (an empty argument refuses before any run)" if guard else "n/a: the vectors validate nothing beyond their typed signature",
                "@R002 (a missing executable refuses with CLI_NOT_FOUND)",
                NA_STATE,
                "n/a: one run returns one result",
                "n/a: each run is independent and the sandbox is cleaned",
                f"n/a: the `{n['_timeout_env']}` setting bounds every run and an expired run is killed",
                "n/a: the run holds no credential and the sandbox owns the files",
                "n/a: the sandbox holds the run artifacts and the run cleans it",
            ),
        )
    else:
        scope = "one client class per upstream" if upstreams > 1 else "the one client class"
        rows_intro = Row(
            "R001",
            "One tool per operation",
            f"The connector must register each brief operation as its own tool: one public method of {scope} in `{pkg}/api_client.py`, one served tool named `<prefix>_<method>`.",
            f"the SDK `Connector` in `{pkg}/__init__.py` serves each public method of `{pkg}/api_client.py` as a tool, one prefix per upstream.",
            f"one method per operation in `{pkg}/api_client.py`; the SDK `client_factory` in `{pkg}/auth.py` owns transport, authentication and TLS per upstream.",
            f"When a caller invokes a served {n['Display']} tool.",
            "The tool sends its one request through the SDK client and returns the decoded body.",
            (),
            (),
            ("tests/test_api_client.py::test_each_operation_calls_its_endpoint",),
            (
                "@R002 (an empty id refuses before any request)" if guard else "n/a: the operations validate nothing beyond their typed signature",
                NA_SDK_HTTP,
                NA_STATE,
                "n/a: one request returns one reply",
                "n/a: the SDK client owns retries and each tool call is independent",
                NA_SDK_TIMEOUT,
                NA_AUTHZ,
                NA_STORE,
            ),
        )
    rows = [rows_intro]
    if cli:
        rows.append(
            Row(
                "R002",
                "Every refusal is declared and produced",
                f"Every vector's contract step declares the refusals its run can produce in `{pkg}/connector_contracts.py`: `INVALID_ARGUMENT` when the vector takes arguments, `CLI_NOT_FOUND` when the executable is not on PATH"
                + (
                    ", `TIMEOUT` when the run exceeds its bound, `REPORT_INVALID` when a vector's structured report is missing or unreadable and `OUTPUT_INVALID` when a JSON vector's stdout is no JSON. The client produces every declared code: the argument guard refuses an empty argument before any run, `_command` refuses a missing executable, `_run` bounds every run, `_cases` refuses a report it cannot read and the parse refuses a stdout that is no JSON."
                    if reported and json_stdout
                    else ", `TIMEOUT` when the run exceeds its bound and `REPORT_INVALID` when a vector's structured report is missing or unreadable. The client produces every declared code: the argument guard refuses an empty argument before any run, `_command` refuses a missing executable, `_run` bounds every run and `_cases` refuses a report it cannot read."
                    if reported
                    else " and `TIMEOUT` when the run exceeds its bound and `OUTPUT_INVALID` when a JSON vector's stdout is no JSON. The client produces every declared code: the argument guard refuses an empty argument before any run, `_command` refuses a missing executable, `_run` bounds every run and the parse refuses a stdout that is no JSON."
                    if json_stdout
                    else " and `TIMEOUT` when the run exceeds its bound. The client produces every declared code: the argument guard refuses an empty argument before any run, `_command` refuses a missing executable and `_run` bounds every run."
                ),
                (
                    f"a served tool calls `{pkg}/api_client.py`, whose `_require_argument` guard refuses an empty argument before the run."
                    if guard
                    else f"a served tool calls `{pkg}/api_client.py`, whose `_command` and `_run` helpers refuse the missing executable and the expired run."
                ),
                f"the `{pkg}/api_client.py` helpers and the `Refusal` declarations of every step; no second check.",
                "When a caller invokes a vector tool with an empty argument, the executable is missing or the run exceeds its bound."
                + (" Or a vector that declares `format: json` runs and its stdout is no JSON." if json_stdout else ""),
                "The call refuses with the typed code the contracts declare, before any run or as the run is killed."
                + (" The run that wrote no JSON refuses OUTPUT_INVALID once its stdout is parsed." if json_stdout else ""),
                (("INVALID_ARGUMENT",) if guard else ())
                + ("CLI_NOT_FOUND", "TIMEOUT")
                + (("REPORT_INVALID",) if reported else ())
                + (("OUTPUT_INVALID",) if json_stdout else ()),
                ("R001",),
                (
                    ("tests/test_api_client.py::test_an_empty_argument_refuses_before_the_run",) if guard else ()
                )
                + ("tests/test_api_client.py::test_every_contract_step_declares_its_refusals",),
                (
                    "@self (the argument guard refuses the empty argument and the parse refuses a stdout that is no JSON)"
                    if guard and json_stdout
                    else "@self (the parse refuses a stdout that is no JSON)"
                    if json_stdout
                    else "@self (the argument guard refuses the empty argument)",
                    "@self (CLI_NOT_FOUND refuses the missing executable)",
                    NA_STATE,
                    "n/a: a refusal returns its code and the sandbox is cleaned",
                    "n/a: each run is independent and the sandbox is cleaned",
                    "@self (an expired run is killed with TIMEOUT)",
                    "n/a: the run holds no credential",
                    "n/a: the codes are the connector's own",
                ),
            )
        )
    else:
        codes = (("AUTH_FAILED",) if authed else ()) + ("NOT_FOUND", "INVALID_ARGUMENT", "UPSTREAM_UNAVAILABLE", "RATE_LIMITED", "TIMEOUT")
        if cli_section:
            codes += ("CLI_NOT_FOUND",) + (("REPORT_INVALID",) if reported else ())
        rows.append(
            Row(
                "R002",
                "Every refusal is declared and produced",
                f"Every contract step declares the refusals its call can produce in `{pkg}/connector_contracts.py`: the auth failure of an upstream that declares auth, `NOT_FOUND` where an operation takes a path parameter, `INVALID_ARGUMENT` where it takes any parameter, and `UPSTREAM_UNAVAILABLE`, `RATE_LIMITED` and `TIMEOUT` on every step. The client produces every declared code: the guards raise the parameter codes before any request and the one `_send` helper in `{pkg}/api_client.py` maps the transport exceptions and the error replies to the typed codes.",
                (
                    f"a served tool calls `{pkg}/api_client.py` through the `_require_id` guard and the `_send` mapping."
                    if guard
                    else f"a served tool calls `{pkg}/api_client.py` through the `_send` mapping."
                ),
                f"the `{pkg}/api_client.py` helpers and the `Refusal` declarations of every step; no second check.",
                "When a caller invokes a tool and the call fails: an empty id, a refused argument, a refused credential, a rate limit, a timeout or an unreachable upstream.",
                "The call refuses with the typed code the contracts declare, never as a swallowed result or a raw exception.",
                codes,
                ("R001",),
                (
                    ("tests/test_api_client.py::test_an_empty_id_refuses_with_not_found",) if guard else ()
                )
                + (
                    "tests/test_api_client.py::test_every_contract_step_declares_its_refusals",
                    "tests/test_api_client.py::test_an_error_reply_refuses_with_its_typed_code",
                    "tests/test_api_client.py::test_a_transport_failure_refuses_with_its_typed_code",
                ),
                (
                    "@self (the guards and the `_send` mapping refuse the bad arguments)",
                    NA_SDK_HTTP,
                    NA_STATE,
                    "n/a: a refusal returns its code and changes nothing here",
                    "n/a: the SDK client owns retries; a refusal is returned, not retried",
                    "@self (the `_send` helper maps the timeout to TIMEOUT)",
                    NA_AUTHZ,
                    "n/a: the codes are the connector's own",
                ),
            )
        )
    rows.append(
        Row(
            "R003",
            "The fleet joins",
            f"The connector must state how its {joins} fleet joins work: `specs/{n['fleet']}/spec.md` carries the cross-connector use cases section with at least three competency questions, each naming the join keys, the OWL axioms and object properties, the SHACL shapes and the UQL sketch; `{pkg}/ontology/{n['short']}.ttl` declares the join properties with their ranges in declared core classes.",
            f"the generated `tests/test_ontology.py` reads `{pkg}/ontology/{n['short']}.ttl` and asserts every declared join property exists with a core-class range.",
            f"the join properties of the ontology and the cross-connector use cases section of the spec; the join keys are the shared identities the fleet queries on.",
            "When a fleet agent asks a question that joins this connector's classes with the classes of other connectors.",
            "The join is reachable: every declared join property exists in the ontology with its range in a declared core class.",
            (),
            ("R001",),
            ("tests/test_ontology.py::test_the_join_properties_exist_with_core_ranges",),
            (
                "n/a: the ontology file takes no input",
                "@R001 (the join properties name this connector's record classes)",
                "n/a: the ontology file is static data",
                "n/a: the ontology file loads whole",
                "n/a: no I/O beyond a file read",
                "n/a: the test reads one file",
                "n/a: the ontology holds no credential or data",
                "@self (a missing join property or a non-core range fails the test)",
            ),
        )
    )
    return rows


def contract_files(n: dict[str, str], geo: str) -> dict[str, str]:
    """The two seam documents of the geospatial recipe, one per cross-repo seam."""
    sid = n["spec_id"]
    return {
        "contracts/geospatial-event-mapping.md": f"""# Seam: geospatial class mapping

Provider: medulla MEDULLA-GEOSPATIAL-R001
Consumer: {n['fleet']} {sid}-R003

## Wire shape

The declared source `{n['short_snake']}_items` sets `ontology_class` to `{geo}`. The connector never redeclares the class.

## Refusal codes

The connector adds no refusal code. The engine refuses a mapping onto an unknown class.

## Authoritative types

The geospatial-v1 `{geo}` class in medulla. The `source_meta` helper in `scion_sdk.ingest.live_declaration`.

## Test vectors

`tests/test_api_client.py::test_the_declared_source_maps_onto_the_geospatial_class`.
""",
        "contracts/geospatial-live-feed.md": f"""# Seam: geospatial live-feed convention

Provider: scion-sdk SCION-SOURCE-INGEST-R018
Consumer: {n['fleet']} {sid}-R003

## Wire shape

The source declaration follows the geospatial live-feed family convention. The SDK source lifecycle owns bounded sweeps, durable receipts and checkpoint advance. The connector holds no retention code.

## Refusal codes

The connector adds no refusal code of its own for the sweep.

## Authoritative types

The `source_meta` helper in `scion_sdk.ingest.live_declaration`.

## Test vectors

`tests/test_api_client.py::test_the_declared_source_maps_onto_the_geospatial_class`.
""",
    }


def wrap_rows(n: dict[str, str]) -> list[Row]:
    """The rows of a wrapped-upstream connector (US-CONNECTOR-BUILDER-R012.2)."""
    pkg, upper = n["pkg"], n["upper"]
    na_state = "n/a: the middleware holds no state between calls"
    return [
        Row(
            "R001",
            "Declare the upstream",
            f"The connector must declare one upstream MCP server in `{pkg}/upstreams.py` with a credential reference and a TLS profile setting. The repository must ship no host name.",
            f"the SDK `Connector` in `{pkg}/__init__.py` reads `UPSTREAMS` from `{pkg}/upstreams.py`.",
            f"one `UpstreamDecl` built by `build_upstreams`; the URL, the credential reference and the TLS profile are settings.",
            f"When the connector starts with `{upper}_UPSTREAM_URL` set.",
            "The connector declares one upstream with a credential reference and ships no host name.",
            (),
            (),
            ("tests/test_upstreams.py::test_upstream_declared_without_host",),
            (
                "n/a: the declaration takes settings only and a missing URL declares no upstream",
                "@R004 (an unset credential refuses the call)",
                "n/a: the declaration is built once at import",
                "n/a: the declaration loads whole or not at all",
                "n/a: the declaration is static data",
                "n/a: the SDK upstream registry owns connection timeouts",
                "n/a: the declaration holds a credential reference and never a value",
                "n/a: the declaration holds no stored data",
            ),
        ),
        Row(
            "R002",
            "Serve every upstream tool typed",
            "The connector must serve every upstream tool as `<prefix>_<tool>` with a typed input schema.",
            f"the SDK upstream registry mounts the upstream of `{pkg}/upstreams.py` under the connector namespace.",
            "the provider's own schemas pass through the SDK registry unchanged; the connector adds no tool of its own for them.",
            "When the SDK mounts the declared upstream.",
            "Every upstream tool is served under the connector namespace with a typed input schema.",
            (),
            ("R001",),
            ("tests/test_coverage.py::test_served_tools_cover_upstream_with_typed_schemas",),
            (
                "n/a: the provider's schemas define the input and the SDK validates it",
                "@R001 (the declaration names the upstream)",
                "n/a: the SDK registry serializes mounting",
                "n/a: the SDK registry mounts the tool list as a whole",
                "n/a: listing tools is a read",
                "n/a: the SDK upstream registry owns connection timeouts",
                "@R003 (a write needs approval)",
                "@R001 (a changed upstream is caught by the fingerprint check of the declaration)",
            ),
        ),
        Row(
            "R003",
            "Write approval",
            "Every write tool must ask for approval through the SDK confirmation. An unapproved write must send nothing upstream.",
            f"every served call passes `GovernanceMiddleware.on_call_tool` in `{pkg}/governance.py` before the upstream.",
            "one middleware; a write is a tool whose verb changes state and that is not annotated read-only.",
            "When a caller invokes a write tool.",
            "The write asks for approval and an unapproved write sends nothing upstream.",
            ("WRITE_NOT_APPROVED",),
            ("R002",),
            ("tests/test_governance.py::test_unapproved_write_sends_nothing_upstream",),
            (
                "@self (an unapproved write is refused)",
                "n/a: the SDK confirmation is part of the server",
                na_state,
                "@R006 (an approved write that fails is still audited)",
                "n/a: a repeated write asks for approval again",
                "n/a: the SDK confirmation owns the wait",
                "@self (the approval is the authorization boundary)",
                "n/a: the middleware holds no stored data",
            ),
        ),
        Row(
            "R004",
            "Typed refusals",
            "An unset credential, a rate limit and an upstream error must each return a typed code.",
            f"`GovernanceMiddleware.on_call_tool` in `{pkg}/governance.py` wraps the upstream call and maps each failure to a code.",
            "the codes are the `REFUSAL_CODES` tuple of `governance.py`; the tool `connector_refusal_codes` lists them.",
            "If the credential is unset, the upstream rate-limits the call or the upstream fails.",
            "The call returns a typed refusal code instead of a raw exception.",
            ("CREDENTIAL_UNSET", "RATE_LIMITED", "UPSTREAM_ERROR"),
            ("R002",),
            ("tests/test_governance.py::test_each_failure_has_a_typed_code",),
            (
                "@R005 (a scope outside the allow list refuses)",
                "@self (an unset credential refuses)",
                na_state,
                "@self (an upstream error becomes a code)",
                "n/a: a failed call is repeated by the caller and the middleware keeps no record",
                "@self (a rate limit becomes a code)",
                "n/a: the credential reference is the only secret and it is never returned",
                "n/a: the codes are a fixed tuple of the generated package",
            ),
        ),
        Row(
            "R005",
            "Scope allow list",
            f"A call that names a scope outside `{upper}_ALLOWED_SCOPES` must be refused before any upstream request.",
            f"`GovernanceMiddleware.on_call_tool` in `{pkg}/governance.py` checks each argument named in `SCOPE_ARGUMENTS`.",
            "one allow-list check before the upstream call; the scope argument names are generated from `--scope-arg`.",
            f"If a call names a scope outside `{upper}_ALLOWED_SCOPES`.",
            "The call is refused before any upstream request.",
            ("SCOPE_NOT_ALLOWED",),
            ("R002",),
            ("tests/test_governance.py::test_foreign_scope_refused_before_upstream",),
            (
                "@self (a foreign scope refuses)",
                "n/a: the allow list is a setting and an empty list refuses every scope",
                na_state,
                "n/a: the check runs before any request",
                "n/a: the check is a pure read",
                "n/a: the check does no I/O",
                "@self (the allow list is the scope boundary)",
                "n/a: the allow list is a setting read per call",
            ),
        ),
        Row(
            "R006",
            "Audit",
            "Every write must record the tool, the arguments, the caller and the approval. The record must hold no credential.",
            f"`GovernanceMiddleware.on_call_tool` in `{pkg}/governance.py` logs each completed write to the `{pkg}.audit` logger.",
            "one `_redacted` helper masks every argument whose name holds a secret word.",
            "When a write tool completes.",
            "The audit log records the tool, the arguments, the caller and the approval without a credential.",
            (),
            ("R003",),
            ("tests/test_governance.py::test_audit_record_redacts_secrets",),
            (
                "n/a: the record is built from the arguments the call already validated",
                "n/a: the logger is part of the Python runtime",
                na_state,
                "@R003 (a write that never completed is not recorded)",
                "n/a: each completed write is one record",
                "n/a: logging does no network I/O",
                "@self (the secret words are redacted)",
                "n/a: the record holds no stored data beyond the log line",
            ),
        ),
    ]


def _stories(rows: list[Row], n: dict[str, str]) -> list[tuple[str, str, str, str]]:
    first = rows[0]
    out = [("Call a tool", f"An operator calls a served {n['Display']} tool.", "a valid call", first.outcome.rstrip(".").lower().replace("the tool", "the tool"))]
    if len(rows) > 1:
        second = rows[1]
        out.append((second.title, f"A caller makes the call the row refuses: {second.trigger.rstrip('.').lower()}.", "that call", second.outcome.rstrip(".")))
    return out


def spec_files(
    n: dict[str, str],
    out: dict[str, str],
    kind: str,
    rows: list[Row],
    notes: list[tuple[str, str]],
    proxy: bool = False,
    geo: str | None = None,
    cli: bool = False,
) -> dict[str, str]:
    """Every file of `specs/<fleet>/`, keyed by file name."""
    sid, pkg, short, fleet = n["spec_id"], n["pkg"], n["short"], n["fleet"]
    wrap = kind == "wrap"

    def cite(path: str, needle: str) -> str:
        return f"`{path}:{line_of(out[path], needle)}`"

    ontology = f"{pkg}/ontology/{short}.ttl"
    test_file = "tests/test_governance.py" if wrap else "tests/test_api_client.py"
    if wrap:
        grounding = [
            f"Entry point: {cite(f'{pkg}/__init__.py', 'connector = Connector(')} declares the SDK `Connector` over the upstream and the governance registration.",
            f"Data store: none. The connector holds no store; the upstream is declared in {cite(f'{pkg}/upstreams.py', 'def build_upstreams')}.",
            f"Caller: every served call passes {cite(f'{pkg}/governance.py', 'class GovernanceMiddleware')} before the upstream.",
            f"Probe: {cite(f'{pkg}/probe.py', 'def main')} reports upstream drift without writing a file.",
            f"Contract: {cite(f'{pkg}/connector_contracts.py', 'CONTRACTS = (')} declares the tool-use contracts and the typed refusal `CREDENTIAL_UNSET`.",
            f"Source declaration: {cite(f'{pkg}/connector_sources.py', 'SOURCES = ')} holds no source until a read is mapped.",
            f"Ontology: {cite(ontology, ' a owl:Class')} declares the operation class.",
            f"Tests: {cite(test_file, 'def test_')} and the files beside it bind rows `{sid}-R001` to `{sid}-R006`.",
            f"Existing rows: `{sid}-R001` to `{sid}-R006` in [requirements.md](requirements.md).",
            "Cross-repo row: `SCION-CONNECTOR-CONTROL-R914` (the SDK upstream registry the declaration relies on).",
        ]
        assumptions = [
            f"A-1: The provider publishes one MCP server reachable over HTTP or stdio. Status: resolved-by-fact {cite(f'{pkg}/upstreams.py', 'kind=')}. Decision: declare it as the one upstream.",
            f"A-2: Typed refusals are the connector's own codes. Status: resolved-by-fact {cite(f'{pkg}/governance.py', 'REFUSAL_CODES = (')}. Decision: return a code, never a raw exception.",
            "A-3: The scope argument names are known when the connector is generated. Status: decided D-1. Decision: pass them with `--scope-arg`; with none, no scope check runs.",
        ]
        gap = {
            "crud": f"`{sid}-R002`",
            "consumers": f"`{sid}-R002`",
            "config": f"`{sid}-R001`",
            "docs": "n/a: README and packaged skills describe the tools; no row owns prose",
            "observability": f"`{sid}-R006`",
            "security-privacy": f"`{sid}-R003`",
            "performance": "n/a: the SDK upstream registry owns pooling and timeouts",
            "deploy": "n/a: the SDK and pipelines own images and rendering",
            "non-goals": f"`{sid}-R005`",
        }
        decisions = ["D-1: With no `--scope-arg` the scope check is empty; add the argument names before the first release."]
        contradictions: list[str] = []
        alternatives = [
            "Re-implement the provider tools as `Api` methods. Rejected: the provider's typed schemas already pass through the SDK registry.",
            "Skip write approval for read-looking verbs. Rejected: the verb list is the only signal a wrapped tool gives, so a write is anything not annotated read-only.",
            "Call the provider from the connector without governance. Rejected: refusals, approval and audit are the point of the wrapper.",
        ]
        summary = (
            f"The connector mounts the provider's MCP server as one SDK upstream and adds governance on every call: typed refusals, write approval, a scope allow list and an audit record. "
            "A fleet agent reaches it through arbora. The runtime owner is `scion-sdk`, whose `Connector` and upstream registry this package reuses."
        )
        structure = [
            (f"{pkg}/__init__.py", "new", "Connector declaration"),
            (f"{pkg}/upstreams.py", "new", "the one declared upstream"),
            (f"{pkg}/governance.py", "new", "refusals, approval, scope, audit"),
            (f"{pkg}/probe.py", "new", "upstream drift probe"),
            (f"{pkg}/connector_contracts.py", "new", "tool use, links, locations, roles"),
            (f"{pkg}/connector_sources.py", "new", "declared sources (none yet)"),
            (f"{pkg}/ontology/", "new", "operation ontology"),
            ("tests/", "new", "bound tests"),
        ]
        design = [
            f"**Owner:** {fleet} owns every row; `scion-sdk` owns the runtime and the upstream registry.",
            "**Cohesion:** the connector adds data and one middleware; it re-implements no provider tool.",
            "**Dependency direction:** the package depends on `scion-sdk` only.",
            "**Interface depth:** None. The middleware reuses the SDK confirmation and registration hooks.",
            "**Special cases:** an unset credential, a rate limit and an upstream error each return a typed code.",
            "**State:** none.",
            "**Environment:** Python 3.12–3.14; the tests start no provider and open no external socket.",
        ]
        chain = [
            "A fleet agent reaches the server through arbora over MCP.",
            f"The `Connector` in `{pkg}/__init__.py` mounts the upstream and installs the governance middleware.",
            "The SDK upstream registry forwards each approved call to the provider server.",
        ]
        seams = ["none: the SDK upstream registry owns the wire shape and the connector shares no contract with another repository."]
        code = [f"../../{pkg}/upstreams.py", f"../../{pkg}/governance.py", "../../tests/"]
        scope_in = f"the upstream declaration, the governance, the prompts, skills and ontology of {n['Display']}."
        outcome = f"The {n['Display']} connector serves the provider's MCP tools under governance: typed refusals, write approval, a scope allow list and an audit record."
    elif kind == "brief":
        guard = any(r.rid == "R002" for r in rows)
        first = n["clients"].split(",")[0].strip()
        client_line = (
            f"Client: {cite(f'{pkg}/auth.py', 'def get_client')} returns the client; the command and the run bound are settings read per call."
            if cli
            else f"Client: {cite(f'{pkg}/auth.py', 'client_factory(')} builds the SDK-governed HTTP client of each upstream."
        )
        grounding = [
            f"Entry point: {cite(f'{pkg}/__init__.py', 'connector = Connector(')} declares the SDK `Connector` over the brief's clients, one prefix per upstream.",
            f"Caller: each served tool calls {cite(f'{pkg}/api_client.py', f'class {first}')} (the brief's {('vectors' if cli else 'operations')}).",
            client_line,
            f"Contract: {cite(f'{pkg}/connector_contracts.py', 'from .contracts import')} re-exports the served tuples; the declarations live one module per resource in `{pkg}/contracts/`, each step declaring the refusals its call can produce.",
            f"Source declaration: {cite(f'{pkg}/connector_sources.py', 'SOURCES')} "
            + ("holds one declared source per vector." if cli else "holds the declared sources."),
            f"Ontology: {cite(ontology, ' a owl:Class')} declares the record classes with their catalog parents and the join properties.",
            f"Tests: {cite(test_file, 'def test_each_operation_calls_its_endpoint')} binds row `{sid}-R001`.",
            f"Existing rows: {', '.join(f'`{sid}-{r.rid}`' for r in rows)} in [requirements.md](requirements.md).",
        ]
        if guard:
            guard_name = "_require_argument" if cli else "_require_id"
            guard_what = "an empty argument before any run" if cli else "an empty id before any request"
            guard_test = "test_an_empty_argument_refuses_before_the_run" if cli else "test_an_empty_id_refuses_with_not_found"
            grounding.insert(2, f"Guard: {cite(f'{pkg}/api_client.py', f'def {guard_name}')} refuses {guard_what}.")
            grounding.append(f"Test of the guard: {cite(test_file, f'def {guard_test}')} binds row `{sid}-R002`.")
        grounding.append(
            f"Refusals: {cite(test_file, 'def test_every_contract_step_declares_its_refusals')} binds row `{sid}-R002` over every contract step."
        )
        grounding.append(f"Join test: {cite('tests/test_ontology.py', 'def test_the_join_properties_exist_with_core_ranges')} binds row `{sid}-R003`.")
        grounding.append("Cross-repo row: `SCION-CONNECTOR-CONTROL-R019.1` (the SDK components the connector builds on).")
        if cli:
            assumptions = [
                f"A-1: The command, its vectors and their argument templates come from the connector brief. Status: decided D-1. Decision: every run is a bounded subprocess the brief's arguments build.",
                "A-2: The vectors are the brief's real ones. Status: decided D-2. Decision: extend the vectors and the rows in the same change.",
            ]
        else:
            assumptions = [
                "A-1: The upstreams, their auth and their operations come from the connector brief. Status: decided D-1. Decision: the SDK client factory owns transport, authentication and TLS of each upstream.",
                "A-2: The operations are the brief's real ones. Status: decided D-2. Decision: extend the operations and the rows in the same change.",
            ]
        if guard:
            guard_name = "_require_argument" if cli else "_require_id"
            guarded_input = "An empty argument is the one input the connector guards." if cli else "An empty id is the one input the connector guards."
            let_rest = "let the executable refuse the rest." if cli else "let the provider refuse the rest."
            assumptions.append(
                f"A-3: {guarded_input} Status: resolved-by-fact {cite(f'{pkg}/api_client.py', f'def {guard_name}')}. Decision: guard that one input and {let_rest}"
            )
        gap = {
            "crud": f"`{sid}-R001`",
            "consumers": f"`{sid}-R001`",
            "config": "n/a: the command and the run bound are settings read per call"
            if cli
            else "n/a: each upstream owns its base-URL and credential variables through the SDK client factory",
            "docs": "n/a: README and packaged skills describe the tools; no row owns prose",
            "observability": "n/a: the SDK serve path owns trace events and metrics for every tool",
            "security-privacy": f"`{sid}-R002`",
            "performance": "n/a: one bounded subprocess per call" if cli else "n/a: one provider request per call, bounded by the SDK client",
            "deploy": "n/a: the SDK and pipelines own images and rendering",
            "non-goals": f"`{sid}-R001`",
        }
        decisions = [
            "D-1: The brief names the recipe; the generated methods build each request or run from the brief's templates."
            if cli
            else "D-1: The brief names the upstreams and their auth; the SDK client factory owns the wire.",
            "D-2: The generated operations are the brief's; the connector author extends the rows in the same change.",
            "D-3: The fleet joins are stated in the spec and the join properties are declared in the ontology.",
        ]
        contradictions = []
        alternatives = (
            [
                "One generic tool with a command argument. Rejected: each vector is its own tool so the argument schema is typed and the run bounded per vector.",
                "A hand-written subprocess runner in the connector body. Rejected: the vector templates stay data the brief declares; the bound and the sandbox are the one `_run` helper.",
                "Declare the join classes in another connector's pack. Rejected: the fleet joins classes through the catalog parents and the join properties this pack declares.",
            ]
            if cli
            else [
                "One generic tool with an action argument. Rejected: each operation is its own tool so risk classes and approvals attach to one operation.",
                "A hand-written HTTP client. Rejected: the SDK client factory owns authentication, TLS, retries and rotation.",
                "Declare the join classes in another connector's pack. Rejected: the fleet joins classes through the catalog parents and the join properties this pack declares.",
            ]
        )
        summary = (
            f"The connector serves one tool per brief vector, every run bounded and sandboxed, and declares its contracts, prompts, skills and ontology as data. "
            f"The spec states the {n['joins']} fleet joins its classes make. A fleet agent reaches it through arbora. "
            "The runtime owner is `scion-sdk`, whose `Connector` this package reuses."
            if cli
            else f"The connector serves one tool per brief operation across its upstreams and declares its sources, contracts, prompts, skills and ontology as data. "
            f"The spec states the {n['joins']} fleet joins its classes make. A fleet agent reaches it through arbora. "
            "The runtime owner is `scion-sdk`, whose `Connector` and `client_factory` this package reuses."
        )
        structure = [
            (f"{pkg}/__init__.py", "new", "Connector declaration"),
            (
                f"{pkg}/api_client.py",
                "new",
                ("one bounded method per brief vector" if cli else "one method per brief operation")
                + ("" if not guard else (" and the argument guard" if cli else " and the id guard")),
            ),
            (f"{pkg}/auth.py", "new", "the one client of the vectors" if cli else "one client from SDK components per upstream"),
            (f"{pkg}/connector_contracts.py", "new", "the declaration entry: re-exports the served tuples"),
            (f"{pkg}/contracts/", "new", "one module per resource, the aggregator, the locations"),
            (f"{pkg}/connector_sources.py", "new", "declared sources"),
            (f"{pkg}/ontology/", "new", "record classes and join properties"),
            ("tests/test_api_client.py", "new", "bound tests"),
            ("tests/test_ontology.py", "new", "the join-property test"),
        ]
        design = [
            f"**Owner:** {fleet} owns every row; `scion-sdk` owns the runtime.",
            "**Cohesion:** one method per " + ("vector" if cli else "operation") + "; contracts are data.",
            "**Dependency direction:** the package depends on `scion-sdk` only.",
            "**Interface depth:** None. The tools reuse the SDK `Connector` registration; no extra abstraction layer exists.",
            "**Special cases:** " + ("an empty argument refuses before any run." if cli and guard else "an empty id refuses before any request." if guard else "none."),
            "**State:** none.",
            "**Environment:** Python 3.12–3.14; the tests mock the " + ("executable" if cli else "transport") + " and open no socket.",
        ]
        chain = [
            "A fleet agent reaches the server through arbora over MCP.",
            (
                f"The `Connector` in `{pkg}/__init__.py` serves each brief vector as a bounded, sandboxed tool under the `{n['short_snake']}` prefix."
                if cli
                else f"The `Connector` in `{pkg}/__init__.py` serves each brief operation as a tool, one prefix per upstream."
            ),
            (
                "The run executes the brief's command in the sandbox and returns its exit code, stdout and artifacts."
                if cli
                else "The SDK source lifecycle reads the declared sources and calls the read tool for each sweep."
            ),
        ]
        seams = ["none: the SDK components own the wire shape and the connector shares no contract with another repository."]
        code = [f"../../{pkg}/api_client.py", f"../../{pkg}/connector_sources.py", "../../tests/"]
        scope_in = (
            f"the vectors, prompts, skills, ontology and fleet joins of {n['Display']}."
            if cli
            else f"the operations, source mappings, prompts, skills, ontology and fleet joins of {n['Display']}."
        )
        outcome = (
            f"The {n['Display']} connector serves one MCP tool per brief vector and states the fleet joins."
            if cli
            else f"The {n['Display']} connector serves one MCP tool per brief operation and states the fleet joins."
        )
        spec_assumptions = (
            [
                f"The {n['Display']} executable stays on PATH; every run stays bounded by the timeout setting.",
                "The SDK keeps owning the run bound, the sandbox and the typed refusal path.",
                "The vectors are the brief's real ones; extending them extends the rows in the same change.",
            ]
            if cli
            else [
                f"The {n['Display']} upstreams stay reachable at the configured base URLs.",
                "The SDK keeps owning transport, authentication, TLS and retries.",
                "The operations are the brief's real ones; extending them extends the rows in the same change.",
            ]
        )
    else:
        guard = any(r.rid == "R002" for r in rows)
        grounding = [
            f"Entry point: {cite(f'{pkg}/__init__.py', 'connector = Connector(')} declares the SDK `Connector` over `Api` and `get_client`.",
            f"Caller: each served tool calls {cite(f'{pkg}/api_client.py', 'class Api')} (`Api`).",
            f"Client: {cite(f'{pkg}/auth.py', '_http = client_factory(')} builds the SDK-governed HTTP client.",
            f"Data store: none. The connector holds no store; the provider is read through {cite(f'{pkg}/auth.py', 'def get_client')}.",
            f"Contract: {cite(f'{pkg}/connector_contracts.py', 'CONTRACTS = (')} declares the tool-use contracts and the typed refusal `NOT_FOUND`.",
            f"Source declaration: {cite(f'{pkg}/connector_sources.py', 'SOURCES = (')} holds the declared sources.",
            f"Ontology: {cite(ontology, ' a owl:Class')} declares the connector classes.",
            f"Tests: {cite(test_file, 'def test_each_operation_calls_its_endpoint')} binds row `{sid}-R001`.",
            f"Existing rows: {', '.join(f'`{sid}-{r.rid}`' for r in rows)} in [requirements.md](requirements.md).",
        ]
        if guard:
            grounding.insert(2, f"Guard: {cite(f'{pkg}/api_client.py', 'def _require_id')} refuses an empty id before any request.")
            grounding.append(f"Test of the guard: {cite(test_file, 'def test_an_empty_id_refuses_with_not_found')} binds row `{sid}-R002`.")
        if proxy:
            grounding.append(f"Optional upstream: {cite(f'{pkg}/upstreams.py', 'def build_upstreams')} declares the provider MCP server while its switch is on.")
        grounding.append("Cross-repo row: `SCION-CONNECTOR-CONTROL-R019.1` (the SDK components the connector builds on).")
        assumptions = [
            f"A-1: The provider API takes a bearer token over the base URL. Status: decided D-1. Decision: {cite(f'{pkg}/auth.py', 'auth=Bearer(')} uses `Bearer`; swap it for the provider's scheme.",
            f"A-2: The sample operations stand in for the provider's real ones. Status: decided D-2. Decision: replace `Api` and its rows with the real operations before the first release.",
        ]
        if guard:
            assumptions.append(
                f"A-3: An empty id is the one input the connector guards. Status: resolved-by-fact {cite(f'{pkg}/api_client.py', 'def _require_id')}. Decision: guard that one input and let the provider refuse the rest."
            )
        gap = {
            "crud": f"`{sid}-R001`",
            "consumers": f"`{sid}-R001`",
            "config": "n/a: the connector adds one base-URL variable and one token variable owned by the SDK client factory",
            "docs": "n/a: README and packaged skills describe the tools; no row owns prose",
            "observability": "n/a: the SDK serve path owns trace events and metrics for every tool",
            "security-privacy": f"`{sid}-R002`" if guard else f"`{sid}-R001`",
            "performance": "n/a: one provider request per call, bounded by the SDK client",
            "deploy": "n/a: the SDK and pipelines own images and rendering",
            "non-goals": f"`{sid}-R001`",
        }
        decisions = [
            "D-1: Bearer authentication is the starting point; the provider's scheme replaces it in `auth.py`.",
            "D-2: The generated operations are samples; the connector author replaces them and extends the rows in the same change.",
        ]
        contradictions = []
        alternatives = [
            "One generic tool with an action argument. Rejected: each operation is its own tool so risk classes and approvals attach to one operation.",
            "A hand-written HTTP client. Rejected: the SDK client factory owns authentication, TLS, retries and rotation.",
            "A bespoke error type per connector. Rejected: refusals are one SDK type, and a second type would diverge from the fleet.",
        ]
        summary = (
            f"The connector serves one tool per {n['Display']} API operation and declares its sources, contracts, prompts, skills and ontology as data. "
            "A fleet agent reaches it through arbora. The runtime owner is `scion-sdk`, whose `Connector` and `client_factory` this package reuses."
        )
        structure = [
            (f"{pkg}/__init__.py", "new", "Connector declaration"),
            (f"{pkg}/api_client.py", "new", "one method per operation" + (" and the id guard" if guard else "")),
            (f"{pkg}/auth.py", "new", "client from SDK components"),
            (f"{pkg}/connector_contracts.py", "new", "tool use, links, locations, roles"),
            (f"{pkg}/connector_sources.py", "new", "declared sources"),
            (f"{pkg}/ontology/", "new", "connector ontology"),
            ("tests/test_api_client.py", "new", "bound tests"),
        ]
        design = [
            f"**Owner:** {fleet} owns every row; `scion-sdk` owns the runtime.",
            "**Cohesion:** one method per operation; sources and contracts are data.",
            "**Dependency direction:** the package depends on `scion-sdk` only.",
            "**Interface depth:** None. The tools reuse the SDK `Connector` registration; no extra abstraction layer exists.",
            "**Special cases:** " + ("an empty id refuses before any request." if guard else "none."),
            "**State:** none.",
            "**Environment:** Python 3.12–3.14; the tests mock the HTTP client and open no socket.",
        ]
        chain = [
            "A fleet agent reaches the server through arbora over MCP.",
            f"The `Connector` in `{pkg}/__init__.py` serves each public `Api` method as a tool.",
            "The SDK source lifecycle reads the declared sources and calls the read tool for each sweep.",
        ]
        seams = ["none: the SDK components own the wire shape and the connector shares no contract with another repository."]
        if geo:
            seams = [
                f"`MEDULLA-GEOSPATIAL-R001`: the stream maps onto `{geo}` ([contract](contracts/geospatial-event-mapping.md)).",
                "`SCION-SOURCE-INGEST-R018`: the source follows the live-feed convention ([contract](contracts/geospatial-live-feed.md)).",
            ]
            grounding += [
                "Cross-repo row: `MEDULLA-GEOSPATIAL-R001` (the geospatial-v1 vocabulary the stream maps onto).",
                "Cross-repo row: `SCION-SOURCE-INGEST-R018` (the geospatial live-feed convention).",
            ]
        code = [f"../../{pkg}/api_client.py", f"../../{pkg}/connector_sources.py", "../../tests/"]
        scope_in = f"the operations, source mappings, prompts, skills and ontology of {n['Display']}."
        outcome = f"The {n['Display']} connector serves one MCP tool per {n['Display']} API operation."
    stories = _stories(rows, n)
    proof = [r.tests[0] for r in rows[:1]] if not wrap else [r.tests[0] for r in rows[2:3]]
    files = {
        "quickstart.md": (
            f"# {sid} quickstart\n\nRun the served proof from a fresh checkout after `uv sync --all-extras`:\n\n"
            + "".join(f"- `uv run pytest {t} -q`\n" for t in proof)
            + f"- `uv run pytest -q`\n\nThe served scenario calls one tool of {n['Display']} through the SDK `Connector` with a mocked client.\n"
        ),
        "checklists/requirements.md": CHECKLIST.format(sid=sid),
    }
    if geo:
        files.update(contract_files(n, geo))
    files.update({
        "spec.md": (
            spec(n, rows, outcome, scope_in, stories, assumptions=spec_assumptions, guard=guard and not cli) + "\n" + n["cross_section"]
            if kind == "brief"
            else spec(n, rows, outcome, scope_in, stories)
        ),
        "plan.md": plan(n, summary, structure, design, seams, code, chain, notes),
        "requirements.md": requirements(sid, rows),
        "tasks.md": tasks(sid, rows),
        "test-spec.md": test_spec(sid, rows),
        "research.md": research(n, grounding, assumptions, gap, contradictions, decisions, alternatives),
    })
    return files
