#!/usr/bin/env python3
"""One-shot connector generation from a connector brief (US-CONNECTOR-BUILDER-R020).

    python3 scaffold_connector.py --brief brief.yml --workspace <workspace.yml> --output-dir /path/to/output
    python3 scaffold_connector.py --check-name <creative-name>-connector

A brief is one YAML document: the creative `name`, a `summary`, the `kind`
(`rest` or `cli`), the recipe block (`upstreams:` for REST, `cli:` for a CLI)
and the fleet `joins:`. The schema below validates it; every violation refuses
with a stable refusal code naming the schema path, and a refused brief writes
nothing. The whole repository — code, tests, specs, gates and content — is
generated from it with zero hand edits:

* Before the brief renders the overlap search reads the workspace manifest
  (`--workspace`) and refuses a connector the fleet already covers, offering
  the extension path (US-CONNECTOR-BUILDER-R020.9, owner rule: fewest
  connectors); the two name lookups refuse a taken or uncheckable name.

* `kind: rest` renders one SDK client class and one `client_factory`
  declaration per upstream, served through the SDK `Connector` with one tool
  prefix per upstream; the generated tests drive `httpx.MockTransport` and
  assert the path, the query, the body and the refusal of each operation.
* `kind: cli` renders one bounded, sandboxed method per argument vector; the
  generated tests drive a fake executable and assert the vector, the bound,
  the sandbox and the artifacts.
* Every record class rolls up onto the parents the declared catalog of the
  pinned medulla release holds (scaffold_catalog.py); a parent the catalog
  does not declare refuses with PARENT_UNDECLARED.
* The generated `spec.md` carries the `## Cross-connector use cases` section
  the fleet connector standard names (PIPE-CONNSPEC-R191), and the generated
  ontology test asserts every declared join property exists with a range in a
  declared core class.

The fleet name follows the creative-name rule (`<creative-name>-connector`,
PIPE-CONNSPEC-R192): `--check-name` checks it against the public package index
and the organization repositories, and refuses to guess when a lookup cannot
complete (NAME_LOOKUP_OFFLINE).
"""

from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the scaffold_* helper modules

from api_surface import DESTRUCTIVE_TOKENS, Operation, SurfaceError, extract_recorded, snake
from condensed_tools import manifest_entries, served_tools
from scaffold_catalog import (
    CORE_NAMESPACE,
    Catalog,
    CatalogError,
    check_ontologies,
    load as load_catalog,
    parents_for,
)
from scaffold_connector import (
    AGENTS,
    CLAUDE_MD,
    CONSTITUTION,
    DEVELOPMENT_SKILL,
    DOCS_INDEX,
    MAIN,
    PRECOMMIT,
    PYPROJECT,
    SDK_CAP,
    SDK_FLOOR,
    SPEC_DASHBOARD,
)
from scaffold_overlap import require_free
from scaffold_standard import PYTEST_INI, TEST_EXTRA, connector_workflow, license_text, refusal_fields
from scaffold_surface import _clean, _endpoint_line, _endpoint_name, _field, _manifest_entry, _method, _pystr

#: The two lookups the naming rule names: the public package index and the
#: organization repositories (PIPE-CONNSPEC-R192).
PYPI_URL = "https://pypi.org/pypi/{fleet}/json"
ORG_URL = "https://api.github.com/repos/Knuckles-Team/{fleet}"

#: The creative name is kebab-case and never carries the suffix itself.
_NAME_RE = re.compile(r"[a-z][a-z0-9]*(-[a-z0-9]+)*")
#: The fleet name is the creative name plus exactly one `-connector` suffix.
_FLEET_RE = re.compile(r"[a-z][a-z0-9]*(-[a-z0-9]+)*-connector")
#: A tool prefix or source fragment: lower-case words joined by underscores.
_PREFIX_RE = re.compile(r"[a-z][a-z0-9]*(_[a-z0-9]+)*")

#: The name tokens the SDK treats a CLI tool as read-only on (`scion_sdk.mcp.method_tools`);
#: the prompt guardrails mirror the annotation rule the SDK serves.
READ_TOKENS = frozenset({"get", "list", "search", "read", "fetch", "find", "query", "count", "ping"})

#: The KISS cap of the aggregated contracts module (US-CONNECTOR-BUILDER-R020.7).
CONTRACTS_CAP = 300
#: The floors of the two libraries the generated tests import directly, pinned
#: the way the scion-sdk pins them.
HTTPX_FLOOR = "0.29.0"
RDFLIB_FLOOR = "7.6.0"

#: The samples of the generated tests: one value per argument type.
_SAMPLES = {"str": "x", "int": 1, "float": 1.0, "bool": True, "list[Any]": [], "dict[str, Any]": {}, "Any": "x"}
#: The reserved host the generated tests bind their mocked client to.
_TEST_BASE = "https://provider.invalid"


class BriefError(SurfaceError):
    """The brief refuses; `code` is a stable refusal code (BRIEF_*, NAME_*, PARENT_UNDECLARED)."""


# --- The brief schema (US-CONNECTOR-BUILDER-R020.1) ---------------------------------

_RECORD = {
    "type": "object",
    "required": ["class", "parent"],
    "additionalProperties": False,
    "properties": {
        "class": {"type": "string", "pattern": "^[A-Z][A-Za-z0-9]*$"},
        "parent": {"type": "string", "minLength": 1},
    },
}

_OPERATION = {
    "type": "object",
    "required": ["name", "method", "path"],
    "additionalProperties": False,
    "properties": {
        "name": {"type": "string", "pattern": "^[a-z][a-z0-9]*(_[a-z0-9]+)*$"},
        "method": {"enum": ["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE"]},
        "path": {"type": "string", "pattern": "^/"},
        "summary": {"type": "string"},
        "query": {"type": "array", "items": {"type": "string"}},
        "body": {"type": "array", "items": {"type": "string"}},
        "fixed": {"type": "object"},
        "destructive": {"type": "boolean"},
    },
}

_UPSTREAM = {
    "type": "object",
    "required": ["prefix", "auth", "record", "operations"],
    "additionalProperties": False,
    "properties": {
        "prefix": {"type": "string", "pattern": "^" + _PREFIX_RE.pattern + "$"},
        "auth": {"enum": ["none", "bearer", "api-key"]},
        "base_url_env": {"type": "string"},
        "token_env": {"type": "string"},
        "key_header": {"type": "string", "minLength": 1},
        "key_query": {"type": "string", "minLength": 1},
        "record": _RECORD,
        "operations": {"type": "array", "minItems": 1, "items": _OPERATION},
    },
}

_VECTOR = {
    "type": "object",
    "required": ["name", "arguments", "args", "record"],
    "additionalProperties": False,
    "properties": {
        "name": {"type": "string", "pattern": "^[a-z][a-z0-9]*(_[a-z0-9]+)*$"},
        "summary": {"type": "string"},
        "arguments": {"type": "array", "items": {"type": "string", "pattern": "^" + _PREFIX_RE.pattern + "$"}},
        "inputs": {"type": "object", "additionalProperties": {"type": "string"}},
        "args": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        "artifacts": {"type": "array", "items": {"type": "string"}},
        "destructive": {"type": "boolean"},
        "record": _RECORD,
    },
}

_CLI = {
    "type": "object",
    "required": ["command", "vectors"],
    "additionalProperties": False,
    "properties": {
        "command": {"type": "string", "minLength": 1},
        "command_env": {"type": "string"},
        "timeout": {"type": "integer", "minimum": 1, "default": 60},
        "timeout_env": {"type": "string"},
        "vectors": {"type": "array", "minItems": 1, "items": _VECTOR},
    },
}

_JOIN_PROPERTY = {
    "type": "object",
    "required": ["name", "domain", "range"],
    "additionalProperties": False,
    "properties": {
        "name": {"type": "string", "pattern": "^[a-z][A-Za-z0-9]*$"},
        "domain": {"type": "string", "pattern": "^[A-Z][A-Za-z0-9]*$"},
        "range": {"type": "string", "minLength": 1},
    },
}

_JOIN = {
    "type": "object",
    "required": ["question", "connectors", "keys", "owl", "shacl", "uql"],
    "additionalProperties": False,
    "properties": {
        "question": {"type": "string", "minLength": 10},
        "connectors": {
            "type": "array",
            "minItems": 1,
            "items": {"type": "string", "pattern": "^" + _NAME_RE.pattern + "$"},
        },
        "keys": {"type": "string", "minLength": 3},
        "owl": {"type": "string", "minLength": 3},
        "shacl": {"type": "string", "minLength": 3},
        "uql": {"type": "string", "minLength": 3},
        "properties": {"type": "array", "items": _JOIN_PROPERTY},
    },
}

SCHEMA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "connector brief",
    "type": "object",
    "required": ["name", "summary", "kind", "joins"],
    "additionalProperties": False,
    "properties": {
        "name": {"type": "string", "pattern": "^" + _NAME_RE.pattern + "$"},
        "summary": {"type": "string", "minLength": 10},
        "kind": {"enum": ["rest", "cli"]},
        "upstreams": {"type": "array", "minItems": 1, "items": _UPSTREAM},
        "cli": {"oneOf": [_CLI, {"type": "array", "minItems": 1, "items": _CLI}]},
        "joins": {"type": "array", "minItems": 3, "items": _JOIN},
    },
    "allOf": [
        {"if": {"properties": {"kind": {"const": "rest"}}}, "then": {"required": ["upstreams"]}},
        {"if": {"properties": {"kind": {"const": "cli"}}}, "then": {"required": ["cli"]}},
    ],
}


def load(path: Path) -> dict[str, Any]:
    """One brief document: read it, validate it against SCHEMA, refuse every violation."""
    try:
        import yaml
    except ImportError:
        raise BriefError("BRIEF_UNREADABLE", f"{path}: PyYAML is not installed") from None
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as error:
        raise BriefError("BRIEF_UNREADABLE", f"{path}: {error}") from None
    except yaml.YAMLError as error:
        raise BriefError("BRIEF_UNREADABLE", f"{path}: {error}") from None
    try:
        import jsonschema
    except ImportError:
        raise BriefError("BRIEF_UNREADABLE", f"{path}: jsonschema is not installed") from None
    try:
        jsonschema.validate(raw, SCHEMA)
    except jsonschema.ValidationError as error:
        where = "/" + "/".join(str(part) for part in error.absolute_path) if error.absolute_path else "/"
        raise BriefError("BRIEF_INVALID", f"{path}{where}: {error.message}") from None
    return raw


# --- The name rule (US-CONNECTOR-BUILDER-R020.2) -------------------------------------


def _probe(url: str) -> str:
    """One lookup: `free` on 404, `taken` on 200, `offline` when it cannot complete."""
    request = urllib.request.Request(url, headers={"User-Agent": "connector-builder"})
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return "taken" if response.status == 200 else "free"
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return "free"
        return "taken" if error.code == 200 else "offline"
    except (urllib.error.URLError, OSError, TimeoutError):
        return "offline"


def _check_fleet(fleet: str) -> None:
    """The two lookups of the naming rule; a taken name and an offline lookup both refuse."""
    for label, url in (("the public package index", PYPI_URL), ("the organization repositories", ORG_URL)):
        found = _probe(url.format(fleet=fleet))
        if found == "taken":
            raise BriefError("NAME_TAKEN", f"{fleet} is already held on {label}")
        if found == "offline":
            raise BriefError("NAME_LOOKUP_OFFLINE", f"the lookup on {label} cannot complete; refusing to guess")


def check_name(fleet: str) -> int:
    """`--check-name`: 0 when both lookups are free, 1 when a lookup holds the name, 2 otherwise."""
    if not _FLEET_RE.fullmatch(fleet):
        print(
            f"refused: NAME_FORMAT: {fleet!r} is not `<creative-name>-connector`: "
            "a kebab-case creative name plus exactly one -connector suffix",
            file=sys.stderr,
        )
        return 2
    try:
        _check_fleet(fleet)
    except BriefError as error:
        print(f"refused: {error}", file=sys.stderr)
        return 1 if error.code == "NAME_TAKEN" else 2
    print(f"{fleet} is free on the package index and in the organization")
    return 0


# --- The brief model ------------------------------------------------------------------


@dataclass(frozen=True)
class _Record:
    """One record class of the brief with its catalog-validated parents."""

    cls: str
    label: str
    parents: tuple[str, ...]


@dataclass(frozen=True)
class _Upstream:
    """One REST upstream: one client class, one client factory, its operations and record."""

    prefix: str
    client: str
    getter: str
    url_env: str
    token_env: str
    auth: str
    key_header: str | None
    key_query: str | None
    record: _Record
    operations: list[Operation]
    source_id: str | None


@dataclass(frozen=True)
class _Vector:
    """One CLI argument vector: one bounded, sandboxed method and its record."""

    name: str
    summary: str
    arguments: tuple[str, ...]
    inputs: dict[str, str]
    args: tuple[str, ...]
    artifacts: tuple[str, ...]
    destructive: bool
    record: _Record


@dataclass(frozen=True)
class _Cli:
    """One CLI of the brief: its command, its settings and its vectors."""

    key: str
    command: str
    command_env: str
    timeout: int
    timeout_env: str
    vectors: tuple[_Vector, ...]


@dataclass(frozen=True)
class _JoinProperty:
    """One declared join property: an object property from a record class onto a core class."""

    name: str
    domain: str
    iri: str
    local: str


def _camel(text: str) -> str:
    return "".join(part.title() for part in re.split(r"[_-]", text) if part)


def _label(text: str) -> str:
    """`BuoyStation` -> `Buoy Station`, `stationNear` -> `Station Near`."""
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", text)


def _record(raw: dict[str, Any], where: str, declared: Catalog) -> _Record:
    """One record declaration; the parent must be a class the declared catalog holds."""
    try:
        parents = parents_for(declared, str(raw["parent"]))
    except CatalogError as error:
        raise BriefError(error.code, f"{where}: {error}") from None
    cls = str(raw["class"])
    return _Record(cls, _label(cls), parents)


def _model(brief: dict[str, Any], n: dict[str, str], declared: Catalog) -> dict[str, Any]:
    """The validated brief model: names, operations, records, vectors and joins."""
    name = str(brief["name"])
    if not _NAME_RE.fullmatch(name) or name.endswith("-connector"):
        raise BriefError(
            "NAME_FORMAT",
            f"the brief name {name!r} must be a kebab-case creative name; the scaffold adds the -connector suffix",
        )
    model: dict[str, Any] = {"upstreams": [], "vectors": [], "clis": [], "joins": brief["joins"], "records": [], "properties": []}
    seen_prefixes: set[str] = set()
    for index, raw in enumerate(brief.get("upstreams", [])):
        prefix = str(raw["prefix"])
        if prefix in seen_prefixes:
            raise BriefError("BRIEF_INVALID", f"/upstreams/{index}/prefix: {prefix!r} is declared twice")
        seen_prefixes.add(prefix)
        where = f"/upstreams/{index}"
        url_env = str(raw.get("base_url_env") or f"{n['upper']}_{prefix.upper()}_BASE_URL")
        token_env = str(raw.get("token_env") or f"{n['upper']}_{prefix.upper()}_TOKEN")
        if raw["auth"] == "bearer" and not token_env:
            raise BriefError("BRIEF_INVALID", f"{where}/auth: a bearer upstream needs a token_env")
        key_header = str(raw["key_header"]) if raw.get("key_header") else None
        key_query = str(raw["key_query"]) if raw.get("key_query") else None
        if raw["auth"] == "api-key":
            if bool(key_header) == bool(key_query):
                raise BriefError(
                    "BRIEF_INVALID",
                    f"{where}/auth: an api-key upstream declares exactly one of key_header or key_query",
                )
        try:
            operations = extract_recorded(raw["operations"])
        except SurfaceError as error:
            raise BriefError("BRIEF_INVALID", f"{where}/operations: {error}") from None
        for operation in operations:
            for param in operation.params:
                if param.place == "query" and param.type not in ("str", "int", "float", "bool"):
                    raise BriefError(
                        "BRIEF_INVALID",
                        f"{where}/operations: {operation.name} takes a {param.type} query argument; "
                        "a query argument is a scalar",
                    )
        record = _record(raw["record"], f"{where}/record", declared)
        reads = [operation for operation in operations if operation.method == "GET"]
        model["upstreams"].append(
            _Upstream(
                prefix=prefix,
                client=f"{_camel(prefix)}Api",
                getter=f"get_{prefix}_client",
                url_env=url_env,
                token_env=token_env,
                auth=str(raw["auth"]),
                key_header=key_header,
                key_query=key_query,
                record=record,
                operations=operations,
                source_id=f"{prefix}_{snake(record.cls)}" if reads else None,
            )
        )
        model["records"].append(record)
    seen_vectors: set[str] = set()
    seen_cli_keys: set[str] = set()
    raw_cli = brief.get("cli")
    cli_rows = raw_cli if isinstance(raw_cli, list) else ([raw_cli] if raw_cli else [])
    for cli_index, cli_raw in enumerate(cli_rows):
        command = str(cli_raw["command"])
        cli_key = re.sub(r"[^a-z0-9]+", "_", command.lower()).strip("_")
        if not cli_key or cli_key in seen_cli_keys:
            raise BriefError(
                "BRIEF_INVALID",
                f"/cli/{cli_index}/command: {command!r} renders no setting key of its own; "
                "every CLI needs a distinct command",
            )
        seen_cli_keys.add(cli_key)
        suffix = "" if len(cli_rows) == 1 else f"_{cli_key.upper()}"
        command_env = str(cli_raw.get("command_env") or f"{n['upper']}{suffix}_COMMAND")
        timeout = int(cli_raw.get("timeout", 60))
        timeout_env = str(cli_raw.get("timeout_env") or f"{n['upper']}{suffix}_TIMEOUT")
        cli_vectors: list[_Vector] = []
        for index, raw in enumerate(cli_raw["vectors"]):
            where = f"/cli/{cli_index}/vectors/{index}"
            arguments = tuple(str(argument) for argument in raw["arguments"])
            if len(set(arguments)) != len(arguments):
                raise BriefError("BRIEF_INVALID", f"{where}/arguments: an argument is declared twice")
            for argument in arguments:
                if argument.startswith("_") or argument in ("self", "confirm", "action", "params_json"):
                    raise BriefError("BRIEF_INVALID", f"{where}/arguments: {argument!r} is not a tool argument")
            vector_name = str(raw["name"])
            if vector_name in seen_vectors:
                raise BriefError("BRIEF_INVALID", f"{where}/name: {vector_name!r} is declared twice across the CLIs")
            seen_vectors.add(vector_name)
            destructive = bool(raw.get("destructive"))
            if DESTRUCTIVE_TOKENS & set(vector_name.split("_")) and not destructive:
                raise BriefError(
                    "BRIEF_INVALID",
                    f"{where}/name: {vector_name!r} names a destructive action; "
                    "declare `destructive: true` to serve it through the SDK's destructive mechanism",
                )
            inputs = {str(file): str(argument) for file, argument in (raw.get("inputs") or {}).items()}
            for argument in inputs.values():
                if argument not in arguments:
                    raise BriefError("BRIEF_INVALID", f"{where}/inputs: {argument!r} is not one of the arguments")
            for token in raw["args"]:
                for held in re.findall(r"\{([^{}]*)\}", str(token)):
                    if held not in arguments:
                        raise BriefError("BRIEF_INVALID", f"{where}/args: {{{held}}} is not one of the arguments")
            record = _record(raw["record"], f"{where}/record", declared)
            cli_vectors.append(
                _Vector(
                    name=vector_name,
                    summary=str(raw.get("summary") or vector_name.replace("_", " ")),
                    arguments=arguments,
                    inputs=inputs,
                    args=tuple(str(token) for token in raw["args"]),
                    artifacts=tuple(str(pattern) for pattern in raw.get("artifacts", [])),
                    destructive=destructive,
                    record=record,
                )
            )
            model["vectors"].append(cli_vectors[-1])
            model["records"].append(record)
        model["clis"].append(
            _Cli(
                key=cli_key,
                command=command,
                command_env=command_env,
                timeout=timeout,
                timeout_env=timeout_env,
                vectors=tuple(cli_vectors),
            )
        )
    if not model["records"]:
        raise BriefError("BRIEF_INVALID", "the brief declares no record class; every connector serves one")
    model["joins"] = _validate_joins(model, n, declared)
    return model


def _validate_joins(model: dict[str, Any], n: dict[str, str], declared: Catalog) -> list[dict[str, Any]]:
    """The fleet joins: at least three, at least two distinct other connectors, every record class joined."""
    joins = model["joins"]
    if len(joins) < 3:
        raise BriefError("BRIEF_INVALID", f"/joins: {len(joins)} joins stated; at least 3 are required")
    others: set[str] = set()
    for join in joins:
        others.update(str(connector) for connector in join["connectors"])
    others.discard(n["fleet"])
    others.discard(n["short"])
    if len(others) < 2:
        raise BriefError(
            "BRIEF_INVALID",
            f"/joins: the section names {len(others)} other fleet connector(s); at least 2 distinct others are required",
        )
    records = {record.cls: record for record in model["records"]}
    joined: set[str] = set()
    seen: set[str] = set()
    for number, join in enumerate(joins, 1):
        for raw in join.get("properties", []):
            where = f"/joins/{number - 1}/properties"
            prop = str(raw["name"])
            if prop in seen:
                raise BriefError("BRIEF_INVALID", f"{where}: {prop!r} is declared twice")
            seen.add(prop)
            domain = str(raw["domain"])
            if domain not in records:
                raise BriefError("BRIEF_INVALID", f"{where}: {domain!r} is not one of the record classes")
            try:
                iri = declared.resolve(str(raw["range"]))
            except CatalogError as error:
                raise BriefError(error.code, f"{where}: {error}") from None
            if not iri.startswith(CORE_NAMESPACE):
                raise BriefError("BRIEF_INVALID", f"{where}: the range {raw['range']!r} is not a declared core class")
            joined.add(domain)
            model["properties"].append(_JoinProperty(name=prop, domain=domain, iri=iri, local=Catalog.local(iri)))
    for cls in sorted(records):
        if cls not in joined:
            raise BriefError(
                "BRIEF_INVALID",
                f"/joins: the record class {cls!r} has no join property; every record class joins the fleet",
            )
    return joins


# --- The renderers --------------------------------------------------------------------


def _names(brief: dict[str, Any]) -> dict[str, str]:
    """The naming fields every template formats with, from the brief's creative name."""
    name = str(brief["name"])
    fleet = f"{name}-connector"
    if not _FLEET_RE.fullmatch(fleet):
        raise BriefError("NAME_FORMAT", f"{fleet!r} is not a valid fleet name")
    short = name
    klass = short.replace("-", " ").title().replace(" ", "")
    return {
        "fleet": fleet,
        "pkg": fleet.replace("-", "_"),
        "short": short,
        "upper": short.replace("-", "_").upper(),
        "Display": short.replace("-", " ").title(),
        "Class": klass,
        "spec_id": f"CONN-{fleet.upper()}",
        "short_snake": short.replace("-", "_"),
        "short_camel": klass[0].lower() + klass[1:],
        "sdk": SDK_FLOOR,
        "sdk_cap": SDK_CAP,
        "test_extra": TEST_EXTRA,
        **refusal_fields(),
    }


def _rest_api_client(n: dict[str, str], upstreams: list[_Upstream]) -> str:
    """One client class per upstream: one method per operation, the docstring verb sets the risk class."""
    guarded = any(param.place == "path" for upstream in upstreams for operation in upstream.operations for param in operation.params)
    destructive = any(operation.risk == "destructive" for upstream in upstreams for operation in upstream.operations)
    parts = [
        f'"""The {n["Display"]} API operations, generated from the connector brief.',
        "",
        "Layer 1: one method per operation, one prefix per upstream. The SDK serves",
        "the condensed surface at layer 2: one tool per resource with a `method`",
        "parameter. The HTTP verb in each docstring sets the operation's risk class:",
        "GET is read-only, PUT and POST write, DELETE is destructive and asks the",
        "caller to confirm.",
        '"""',
        "",
        "from typing import Any",
    ]
    sdk_imports: list[str] = []
    if guarded:
        sdk_imports.append("from scion_sdk.exceptions import RefusalError")
    if destructive:
        sdk_imports.append("from scion_sdk.mcp.destructive import destructive_operation")
    if sdk_imports:
        parts += ["", *sdk_imports]
    parts += [
        "",
        "",
        "def _compact(values: dict[str, Any]) -> dict[str, Any]:",
        '    """The arguments the caller set; an unset optional argument is not sent."""',
        "    return {key: value for key, value in values.items() if value is not None}",
        "",
        "",
        "def _result(response: Any) -> dict[str, Any]:",
        '    """The decoded body, or an empty object for a reply with no body."""',
        '    return response.json() if getattr(response, "content", b"") else {}',
    ]
    if guarded:
        parts += [
            "",
            "",
            "def _require_id(value: Any, name: str = \"id\") -> None:",
            '    """Refuse an empty path argument with the code `connector_contracts.py` declares, before any request."""',
            "    if value is None or value == \"\":",
            f"        {n['refusal_raise']}",
        ]
    for upstream in upstreams:
        parts += ["", "", f"class {upstream.client}:", f'    """One method per {n["Display"]} {upstream.prefix.replace("_", " ").title()} API operation."""', "", "    def __init__(self, http: Any) -> None:", "        self._http = http"]
        for operation in upstream.operations:
            parts.append("")
            for line in _method(operation).splitlines():
                parts.append(line)
    return "\n".join(parts) + "\n"


def _cli_api_client(n: dict[str, str], clis: list[_Cli]) -> str:
    """One method per vector across every CLI: each vector runs its own CLI's bounded, sandboxed run."""
    single = len(clis) == 1
    parts = [
        f'"""The {n["Display"]} CLI vectors, generated from the connector brief.',
        "",
        "Layer 1: one method per vector. A CLI vector claims no operation — it has",
        "no HTTP verb or path — so the served surface comes from the generated",
        "`tools.py` registrar: one hand-written tool per vector, tagged and gated",
        "by the SDK. Every run is bounded by its CLI's timeout setting, runs in a",
        "sandbox the run creates and cleans, and collects the declared artifact",
        "patterns from the sandbox into the result.",
        '"""',
        "",
        "import shutil",
        "import subprocess",
        "import tempfile",
        "from pathlib import Path",
        "from typing import Any",
        "",
        "from scion_sdk.config import setting",
        "from scion_sdk.exceptions import RefusalError",
    ]
    for cli in clis:
        suffix = "" if single else f"_{cli.key}"
        parts += [
            "",
            "",
            f"def _command{suffix}() -> str:",
            '    """The executable name, from the setting with the brief\'s default."""',
            f'    name = setting("{cli.command_env}", {json.dumps(cli.command)})',
            "    if shutil.which(name) is None:",
            '        raise RefusalError("CLI_NOT_FOUND", f"the executable {name!r} is not on PATH")',
            "    return name",
            "",
            "",
            f"def _run{suffix}(",
            "    vector: list[str], inputs: dict[str, str], artifacts: tuple[str, ...]",
            ") -> dict[str, Any]:",
            '    """One bounded run in the sandbox the run creates; the artifacts come back by name."""',
            f'    bound = setting("{cli.timeout_env}", {cli.timeout})',
            f'    with tempfile.TemporaryDirectory(prefix="{n["short_snake"]}-") as sandbox:',
            "        root = Path(sandbox)",
            "        for file, text in inputs.items():",
            '            (root / file).write_text(text, encoding="utf-8")',
            "        try:",
            "            done = subprocess.run(",
            f"                [_command{suffix}(), *vector],",
            "                cwd=root,",
            "                timeout=bound,",
            "                capture_output=True,",
            "                text=True,",
            "                check=False,",
            "            )",
            "        except subprocess.TimeoutExpired:",
        ]
        raise_inline = '            raise RefusalError("TIMEOUT", f"the run exceeded {bound} seconds and was killed") from None'
        if len(raise_inline) <= 88:
            parts.append(raise_inline)
        else:
            parts += [
                "            raise RefusalError(",
                '                "TIMEOUT", f"the run exceeded {bound} seconds and was killed"',
                "            ) from None",
            ]
        parts += [
            "        found = {}",
            "        for pattern in artifacts:",
            "            for path in sorted(root.glob(pattern)):",
            '                found[path.name] = path.read_text(encoding="utf-8", errors="replace")',
            '        return {"exit_code": done.returncode, "stdout": done.stdout, "artifacts": found}',
        ]
    parts += ["", "", "class Api:", f'    """One method per {n["Display"]} CLI vector."""']
    for cli in clis:
        suffix = "" if single else f"_{cli.key}"
        for vector in cli.vectors:
            parts += [
                "",
                _def_line(
                    vector.name,
                    ["self"] + [f"{argument}: str" for argument in vector.arguments],
                    "-> dict[str, Any]:",
                ),
            ]
            parts.append(f'        """{_clean(vector.summary)}."""')
            items = [_vector_item(token, vector.arguments) for token in vector.args]
            parts.append(f"        return _run{suffix}(")
            parts += _collection("            ", "[", items, "],")
            pairs = [f"{json.dumps(file)}: {argument}" for file, argument in vector.inputs.items()]
            parts += _collection("            ", "inputs={", pairs, "},")
            arts = vector.artifacts
            if not arts:
                parts.append("            artifacts=(),")
            elif len(arts) == 1:
                parts.append(f"            artifacts=({json.dumps(arts[0])},),")
            else:
                parts += _collection("            ", "artifacts=(", [json.dumps(value) for value in arts], "),")
            parts.append("        )")
    return "\n".join(parts) + "\n"


def _tool_def(name: str, args: list[str], ret: str) -> str:
    """The `async def` line of one served tool, wrapped the way the formatter wraps it."""
    one = f"    async def {name}({', '.join(args)}) {ret}"
    if len(one) <= 88:
        return one
    inner = f"        {', '.join(args)}"
    if len(inner) <= 88:
        return f"    async def {name}(\n{inner}\n    ) {ret}"
    return f"    async def {name}(\n" + "".join(f"        {argument},\n" for argument in args) + f"    ) {ret}"


def _cli_tools(n: dict[str, str], clis: list[_Cli]) -> str:
    """The served CLI surface: one hand-written tool per vector, registered by the tools-module convention.

    A CLI vector claims no operation, so the SDK's condensed client surface serves
    none of them; the vectors are served as the hand-written tools registered here.
    The SDK tags and gates every tool it registers and stamps a destructive
    declaration; a read vector carries the read annotation; a destructive vector
    declares itself through the SDK's destructive mechanism and the guard asks
    for confirmation before the run.
    """
    prefix = n["short_snake"]
    vectors = [vector for cli in clis for vector in cli.vectors]
    destructive = any(vector.destructive for vector in vectors)
    reads = any(vector.name.split("_", 1)[0] in READ_TOKENS and not vector.destructive for vector in vectors)
    # Only the imports the served vectors use: Context and the destructive
    # mechanism for a destructive vector, the read annotation for a read one.
    blocks = [["import asyncio", "from typing import Any"]]
    third_party = []
    if destructive:
        third_party.append("from fastmcp import Context")
    if reads:
        third_party.append("from mcp.types import ToolAnnotations")
    if destructive:
        third_party.append("from scion_sdk.mcp.destructive import destructive_actions, guard_destructive")
    if third_party:
        blocks.append(third_party)
    blocks.append(["from .auth import get_client"])
    parts = [
        f'"""The {n["Display"]} CLI tools, generated from the connector brief.',
        "",
        "A CLI vector claims no operation, so the SDK serves the vectors as the",
        "hand-written tools registered here: one tool per vector, named",
        f"`{prefix}_<vector>`, tagged and gated by the SDK. A read vector carries the",
        "read annotation; a destructive vector declares itself through the SDK's",
        "destructive mechanism and the guard asks for confirmation before the run.",
        '"""',
        "",
    ]
    parts += ["\n\n".join("\n".join(block) for block in blocks)]
    parts += [
        "",
        "",
        "def register_cli_tools(mcp: Any) -> None:",
        '    """Register one served tool per vector; the SDK tags, gates and stamps them."""',
    ]
    for cli in clis:
        for vector in cli.vectors:
            tool = f"{prefix}_{vector.name}"
            args = [f"{argument}: str" for argument in vector.arguments]
            call_args = ", ".join(vector.arguments)
            reads = vector.name.split("_", 1)[0] in READ_TOKENS and not vector.destructive
            parts += ["", "    @mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))" if reads else "    @mcp.tool()"]
            if vector.destructive:
                parts.append(f'    @destructive_actions("{vector.name}")')
                args += ["ctx: Context | None = None", "confirm: bool = False"]
            parts.append(_tool_def(tool, args, "-> dict[str, Any]:"))
            summary = _clean(vector.summary).rstrip(".")
            if vector.destructive:
                parts.append(f'        """{summary}. Destructive: the SDK guard confirms before the run."""')
            else:
                parts.append(f'        """{summary}."""')
            if vector.destructive:
                held = "{" + (", ".join(f'"{argument}": {argument}' for argument in vector.arguments) or "") + "}"
                parts += [
                    f'        refused = await guard_destructive(ctx, "{vector.name}", {held}, confirm=confirm)',
                    "        if refused is not None:",
                    "            return refused",
                ]
            parts.append(f"        return await asyncio.to_thread(get_client().{vector.name}{', ' + call_args if call_args else ''})")
    return "\n".join(parts) + "\n"


def _collection(indent: str, head: str, elements: list[str], tail: str) -> list[str]:
    """A collection argument: inline when the line fits, else one element per line with a trailing comma — the two shapes ruff-format keeps."""
    inline = f"{indent}{head}" + ", ".join(elements) + tail
    if len(inline) <= 88:
        return [inline]
    return [f"{indent}{head}"] + [f"{indent}    {element}," for element in elements] + [f"{indent}{tail}"]


def _def_line(name: str, args: list[str], ret: str) -> str:
    """The `def` line, wrapped the way the formatter wraps it when it exceeds the line limit."""
    one = f"    def {name}({', '.join(args)}) {ret}"
    if len(one) <= 88:
        return one
    inner = f"        {', '.join(args)}"
    if len(inner) <= 88:
        return f"    def {name}(\n{inner}\n    ) {ret}"
    return f"    def {name}(\n" + "".join(f"        {argument},\n" for argument in args) + f"    ) {ret}"


def _script_literal(script: str) -> str:
    """The string literal the formatter keeps: single quotes when the script needs none, else JSON doubles."""
    if '"' in script and "'" not in script:
        return f"'{script}'"
    return json.dumps(script)


def _setenv(indent: str, name: str, script: str, file_name: str | None = None) -> str:
    """A `monkeypatch.setenv` call in one of the shapes ruff-format keeps, at any width."""
    literal = _script_literal(script)
    fake = f"_fake(tmp_path, {literal}" + (f", {json.dumps(file_name)}" if file_name else "") + ")"
    name_literal = json.dumps(name)
    inline = f"{indent}monkeypatch.setenv({name_literal}, {fake})"
    if len(inline) <= 88:
        return inline
    args = f"{indent}    {name_literal}, {fake}"
    if len(args) <= 88:
        return f"{indent}monkeypatch.setenv(\n{args}\n{indent})"
    element = f"{indent}    {fake},"
    if len(element) <= 88:
        return f"{indent}monkeypatch.setenv(\n{indent}    {name_literal},\n{element}\n{indent})"
    return (
        f"{indent}monkeypatch.setenv(\n"
        f"{indent}    {name_literal},\n"
        f"{indent}    _fake(\n"
        f"{indent}        tmp_path,\n"
        f"{indent}        {literal},\n"
        f"{indent}    ),\n"
        f"{indent})"
    )


def _vector_item(token: str, arguments: tuple[str, ...]) -> str:
    """One vector token: the argument it names, or the literal itself."""
    held = re.fullmatch(r"\{([a-z][a-z0-9]*(_[a-z0-9]+)*)\}", token)
    return held.group(1) if held else json.dumps(token)


def _rest_auth(n: dict[str, str], upstreams: list[_Upstream]) -> str:
    """One `client_factory` declaration per upstream and one getter per client class."""
    names = ["Bearer"] if any(upstream.auth == "bearer" for upstream in upstreams) else []
    names += ["NoAuth"] if any(upstream.auth == "none" for upstream in upstreams) else []
    names += ["ApiKey"] if any(upstream.auth == "api-key" for upstream in upstreams) else []
    names += ["client_factory"]
    keyed = [upstream for upstream in upstreams if upstream.auth == "api-key"]
    parts = [
        f'"""The place each {n["Display"]} upstream client is declared, from SDK components."""',
        "",
        "from scion_sdk.auth.declare import " + ", ".join(sorted(names)),
    ]
    if keyed:
        parts += [
            "",
            "from scion_sdk.config import setting",
            "from scion_sdk.exceptions import RefusalError",
        ]
    parts += [
        "",
        "from .api_client import " + ", ".join(sorted(upstream.client for upstream in upstreams)),
        "",
        "# Auth scheme, TLS profile, delegation, retries and credential rotation are SDK",
        "# components. Swap `Bearer`, `NoAuth` or `ApiKey` for `Basic`, `ClientCredentials`,",
        f"# `RefreshToken` or `SessionLogin` to match the {n['Display']} API.",
    ]
    for upstream in upstreams:
        if upstream.auth == "bearer":
            auth = f'Bearer(env="{upstream.token_env}")'
        elif upstream.auth == "api-key":
            slot = f'header="{upstream.key_header}"' if upstream.key_header else f'query="{upstream.key_query}"'
            auth = f"ApiKey(env=\"{upstream.token_env}\", {slot})"
        else:
            auth = "NoAuth()"
        parts += [
            "",
            f"_{upstream.prefix}_http = client_factory(",
            f'    url_env="{upstream.url_env}",',
            f"    auth={auth},",
            f'    tls="{upstream.prefix}",',
            "    delegation=True,",
            ")",
        ]
    for upstream in upstreams:
        parts += ["", "", f"def {upstream.getter}() -> {upstream.client}:"]
        if upstream.auth == "api-key":
            parts.append(f'    """Return the {upstream.prefix} client; the key setting is checked before any request."""')
            parts.append(f'    if not setting("{upstream.token_env}", ""):')
            one_line = f'        raise RefusalError("API_KEY_MISSING", f"the {upstream.prefix} API key setting {upstream.token_env} is not set")'
            if len(one_line) <= 88:
                parts.append(one_line)
            else:
                parts += [
                    "        raise RefusalError(",
                    '            "API_KEY_MISSING",',
                    f'            f"the {upstream.prefix} API key setting {upstream.token_env} is not set",',
                    "        )",
                ]
        else:
            parts.append(f'    """Return the {upstream.prefix} client over the SDK-governed HTTP client."""')
        parts.append(f"    return {upstream.client}(_{upstream.prefix}_http())")
    return "\n".join(parts) + "\n"


def _cli_auth(n: dict[str, str]) -> str:
    """The one getter of the CLI client; the settings are read per call."""
    return (
        f'"""The place the {n["Display"]} client is declared."""\n\n'
        "from .api_client import Api\n\n\n"
        "def get_client() -> Api:\n"
        '    """Return the CLI client; the command and the bound are settings read per call."""\n'
        "    return Api()\n"
    )


def _init(
    n: dict[str, str],
    clients: list[str],
    getters: list[str],
    prefixes: list[str],
    manifests: list[tuple[str, list[Operation]]] | None = None,
) -> str:
    """The connector declaration: the first upstream on the `Connector`, every further upstream through `extra_registrations`.

    A REST brief's operations carry the declaration manifest the SDK reads at
    serve time: the route constants and the MANIFEST tuple of every upstream
    (US-CONNECTOR-BUILDER-R020.3).
    """
    parts = [
        f'"""MCP connector for {n["Display"]}."""',
        "",
    ]
    if len(clients) > 1:
        # The registration functions below carry the annotation.
        parts += ["from typing import Any", ""]
    parts += [
        "from scion_sdk.connector import Connector",
        "",
        "from .api_client import " + ", ".join(sorted(clients)),
        "from .auth import " + ", ".join(sorted(getters)),
    ]
    if manifests:
        parts += [
            "",
            "# The route each operation serves and the declaration the SDK",
            "# reads at serve time instead of the docstring.",
        ]
        used: set[str] = set()
        constants: dict[tuple[str, str], str] = {}
        for prefix, operations in manifests:
            for operation in operations:
                literal = _pystr(operation.path)
                constants[(prefix, operation.name)] = _endpoint_name(f"{prefix}_{operation.name}", literal, used)
                parts += _endpoint_line(constants[(prefix, operation.name)], literal)
            parts += ["", f"MANIFEST_{prefix.upper()} = ("]
            for entry in manifest_entries(operations):
                parts += _manifest_entry(entry, constants[(prefix, entry["method"])])
            parts.append(")")
    for client, getter, prefix in zip(clients[1:], getters[1:], prefixes[1:], strict=True):
        parts += [
            "",
            "",
            f"def _register_{prefix}_surface(context: Any) -> None:",
            f'    """Serve the {prefix} upstream\'s condensed surface under its own prefix."""',
            "    from scion_sdk.mcp.condensed_surface import register_condensed_surface",
            "",
            "    register_condensed_surface(",
            "        context.server,",
            f"        client_cls={client},",
            f"        get_client={getter},",
            f'        prefix="{prefix}",',
            f"        manifest=MANIFEST_{prefix.upper()},",
            "    )",
        ]
    # One blank line after the import block; after a registration function
    # the two a top-level definition leaves.
    parts += [""] * (2 if len(clients) > 1 else 1)
    parts += [
        "connector = Connector(",
        f"    api={clients[0]},",
        f"    get_client={getters[0]},",
        f'    tool_prefix="{prefixes[0]}",',
    ]
    if manifests:
        parts.append(f"    manifest=MANIFEST_{prefixes[0].upper()},")
    if len(clients) > 1:
        names = [f"_register_{prefix}_surface" for prefix in prefixes[1:]]
        if len(names) == 1:
            # One registration is one tuple: the comma inside the parentheses.
            parts.append(f"    extra_registrations=({names[0]},),")
        else:
            one_line = f"    extra_registrations=({', '.join(names)}),"
            if len(one_line) <= 88:
                parts.append(one_line)
            else:
                parts.append("    extra_registrations=(")
                parts += [f"        {name}," for name in names]
                parts.append("    ),")
    parts += [
        f'    instructions="Operate {n["Display"]}. Read before you change; confirm before you delete.",',
        ")",
        "",
    ]
    return "\n".join(parts)


def _read_tool(upstream: _Upstream) -> str | None:
    """The served tool that reads the upstream's records: the condensed tool serving its first GET."""
    reads = [operation for operation in upstream.operations if operation.method == "GET"]
    if not reads:
        return None
    for tool in served_tools(upstream.operations, prefix=upstream.prefix):
        if any(served.operation.operation_id == reads[0].name for served in tool.operations):
            return tool.name
    raise SurfaceError("SURFACE_UNREACHABLE", f"{upstream.prefix}: the first read has no served tool")


def _sources(n: dict[str, str], upstreams: list[_Upstream]) -> str:
    """One declared source per upstream that reads: the record class, `id_field=id`, the served read tool."""
    entries = []
    for upstream in upstreams:
        tool = _read_tool(upstream)
        if tool is None:
            continue
        entries.append(
            "    source_meta(\n"
            f'        tool="{tool}",\n'
            f'        source_id="{upstream.source_id}",\n'
            f'        record_type="{upstream.record.cls}",\n'
            '        id_field="id",\n'
            f'        ontology_class="{upstream.record.cls}",\n'
            '        fields={"id": "id"},\n'
            "    ),"
        )
    body = "\n".join(entries)
    if not body:
        return (
            '"""Declared data sources: typed data the SDK reads with `load_declaration`."""\n\n'
            "SCHEMA_VERSION = 1\n\n"
            "SOURCES = ()\n"
        )
    return (
        '"""Declared data sources: typed data the SDK reads with `load_declaration`."""\n\n'
        "from scion_sdk.ingest.live_declaration import source_meta\n\n"
        "SCHEMA_VERSION = 1\n\n"
        f"SOURCES = (\n{body}\n)\n"
    )


def _contracts(n: dict[str, str], model: dict[str, Any]) -> str:
    """The aggregator: every tool-use contract, link, data location and role of the brief, as literals."""
    tasks: list[str] = []
    body: list[str] = []
    links: list[str] = []
    for upstream in model["upstreams"]:
        by_id = {operation.name: operation for operation in upstream.operations}
        for tool in served_tools(upstream.operations, prefix=upstream.prefix):
            task = f"{upstream.prefix}-{tool.resource.replace('_', '-')}"
            tasks.append(task)
            params = ["method"]
            guarded = False
            for served in tool.operations:
                operation = by_id[served.operation.operation_id]
                for param in operation.params:
                    if param.required and param.name not in params:
                        params.append(param.name)
                if any(param.place == "path" for param in operation.params):
                    guarded = True
            refusals: list[str] = []
            if guarded:
                refusals.append('Refusal("NOT_FOUND", "no record has the id")')
            if upstream.auth == "api-key":
                refusals.append('Refusal("API_KEY_MISSING", "the API key setting is not set")')
            step = ["            ToolStep(", f'                "{tool.name}",']
            step += _field("                ", "params", [json.dumps(param) for param in params])
            step.append('                result=("id",),')
            if refusals:
                step += _field("                ", "refusals", refusals)
            body.append(
                f'    ToolUseContract(\n        "{task}",\n        (\n' + "\n".join(step) + "\n            ),\n        ),\n    ),"
            )
            link = ["    SurfaceLink(", f'        "{task}",']
            link += _field("        ", "tools", [json.dumps(tool.name)])
            link += [
                f'        prompts=("{n["short"]}-operator", "{n["short"]}-steward"),',
                f'        skills=("{n["short"]}-operations",),',
                "    ),",
            ]
            links.append("\n".join(link))
    for vector in model["vectors"]:
        task = f"{n['short_snake']}-{vector.name.replace('_', '-')}"
        tasks.append(task)
        step = ["            ToolStep(", f'                "{n["short_snake"]}_{vector.name}",']
        step += _field("                ", "params", [json.dumps(argument) for argument in vector.arguments])
        step.append('                result=("exit_code", "stdout", "artifacts"),')
        step += _field(
            "                ",
            "refusals",
            ['Refusal("CLI_NOT_FOUND", "the executable is not on PATH")', 'Refusal("TIMEOUT", "the run exceeded its bound")'],
        )
        body.append(f'    ToolUseContract(\n        "{task}",\n        (\n' + "\n".join(step) + "\n            ),\n        ),\n    ),")
        link = ["    SurfaceLink(", f'        "{task}",']
        link += _field("        ", "tools", [json.dumps(f"{n['short_snake']}_{vector.name}")])
        link += [
            f'        prompts=("{n["short"]}-operator", "{n["short"]}-steward"),',
            f'        skills=("{n["short"]}-operations",),',
            "    ),",
        ]
        links.append("\n".join(link))
    located = [
        (upstream.source_id, _read_tool(upstream), upstream.record.cls, upstream.url_env)
        for upstream in model["upstreams"]
        if upstream.source_id
    ]
    if located:
        locations = ["LOCATIONS = ("]
        for source_id, tool, cls, url_env in located:
            locations += [
                "    DataLocation(",
                f'        "{source_id}",',
                f'        ("{cls}",),',
                f'        "{url_env}",',
                f'        "{tool}",',
                '        federation_key="id",',
                "    ),",
            ]
        locations.append(")")
    else:
        locations = ["LOCATIONS = ()"]
    roles = ["ROLES = (", "    BusinessRole(", '        "steward",']
    roles += _field("        ", "tasks", [json.dumps(task) for task in tasks])
    roles += ["    ),", ")"]
    refusing = any(param.place == "path" for upstream in model["upstreams"] for operation in upstream.operations for param in operation.params)
    keyed = any(upstream.auth == "api-key" for upstream in model["upstreams"])
    names = (
        ["BusinessRole"]
        + (["DataLocation"] if located else [])
        + (["Refusal"] if refusing or keyed or model["vectors"] else [])
        + ["SurfaceLink", "ToolStep", "ToolUseContract"]
    )
    return (
        f'"""What the {n["Display"]} surface declares: tool use, links, data locations and roles.\n\n'
        'The SDK serves these as the `ontology://` contracts resource and answers "how\n'
        'do I do task X" from them. Every tool is called by a step and named by a link.\n'
        '"""\n\n'
        "from scion_sdk.surface_contracts import (\n" + "".join(f"    {name},\n" for name in names) + ")\n\n"
        "CONTRACTS = (\n" + "\n".join(body) + "\n)\n"
        "LINKS = (\n" + "\n".join(links) + "\n)\n" + "\n".join(locations) + "\n" + "\n".join(roles) + "\n"
    )


def _ontology(n: dict[str, str], model: dict[str, Any]) -> str:
    """One class per record class with its dual catalog parents, and the declared join properties."""
    parts = [
        f"@prefix : <https://knuckles-team.github.io/ontology/connector/{n['short']}#> .",
        f"@prefix core: <{CORE_NAMESPACE}> .",
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .",
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
        "",
        f"# {n['Display']} classes. Every class extends the parents the declared catalog of the",
        "# pinned medulla release holds, through rdfs:subClassOf. The pack never imports",
        "# the parent ontology. The join properties carry the fleet joins the spec states.",
        "",
    ]
    for record in model["records"]:
        parts += [
            f":{record.cls} a owl:Class ;",
            f"    rdfs:subClassOf {', '.join(record.parents)} ;",
            f'    rdfs:label "{record.label}" ;',
            f'    rdfs:comment "A {record.label.lower()} record the connector serves." .',
            "",
        ]
    for prop in model["properties"]:
        domain = next(record for record in model["records"] if record.cls == prop.domain)
        parts += [
            f":{prop.name} a owl:ObjectProperty ;",
            f'    rdfs:label "{_label(prop.name).lower()}" ;',
            f'    rdfs:comment "Links a {domain.label.lower()} to the {prop.local.lower()} it joins on." ;',
            f"    rdfs:domain :{prop.domain} ;",
            f"    rdfs:range core:{prop.local} .",
            "",
        ]
    return "\n".join(parts)


def _cross_section(n: dict[str, str], joins: list[dict[str, Any]]) -> str:
    """The `## Cross-connector use cases` section: at least three CQs, each with its four parts."""
    parts = [
        "## Cross-connector use cases",
        "",
        f"The {n['Display']} record classes join with the classes other fleet connectors serve",
        "through the identities below. Each competency question joins this connector's classes",
        "with the classes served by at least two other fleet connectors.",
        "",
    ]
    for number, join in enumerate(joins, 1):
        parts += [
            f"### CQ-{number} {_one_line(join['question'])}",
            "",
            f"- Join keys: {_one_line(join['keys'])}",
            f"- OWL: {_one_line(join['owl'])}",
            f"- SHACL: {_one_line(join['shacl'])}",
            f"- UQL: {_one_line(join['uql'])}",
            "",
        ]
        properties = join.get("properties") or []
        if properties:
            parts.append("The join properties the ontology declares for this question:")
            parts.append("")
            for raw in properties:
                parts.append(
                    f"- `:{raw['name']}` joins `:{raw['domain']}` onto the declared core class "
                    f"`core:{Catalog.local(str(raw['range']))}`."
                )
            parts.append("")
    return "\n".join(parts)


def _one_line(text: str) -> str:
    """One Markdown line: whitespace folded, no trailing dot issues."""
    return " ".join(str(text).split())


def _query_value(value: Any) -> str:
    """The query string httpx sends for one scalar sample value."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _py_literal(value: Any) -> str:
    """A Python literal in the shape ruff-format keeps: double quotes, `True`, trailing-free."""
    if isinstance(value, bool):
        return "True" if value else "False"
    if isinstance(value, (int, float)):
        return repr(value)
    if value is None:
        return "None"
    if isinstance(value, str):
        return json.dumps(value)
    if isinstance(value, dict):
        return "{" + ", ".join(f"{json.dumps(key)}: {_py_literal(item)}" for key, item in value.items()) + "}"
    if isinstance(value, list):
        return "[" + ", ".join(_py_literal(item) for item in value) + "]"
    raise BriefError("BRIEF_INVALID", f"the value {value!r} has no literal shape")


def _sample(operation: Operation) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any] | None]:
    """The sample call of one operation: (arguments, expected query, expected body)."""
    args: dict[str, Any] = {}
    query: dict[str, Any] = {}
    body: dict[str, Any] = {}
    has_body = False
    for param in operation.params:
        value = "1" if param.place == "path" else _SAMPLES.get(param.type, "x")
        args[param.name] = value
        if param.place == "query":
            query[param.wire] = _query_value(value)
        elif param.place == "body":
            body[param.wire] = value
            has_body = True
    for wire, value in operation.fixed:
        body[wire] = value
        has_body = True
    return args, query, (body if has_body else None)


def _row(indent: str, elements: list[str]) -> str:
    """One data row: inline when it fits, else one element per line with a trailing comma."""
    inline = f"{indent}(" + ", ".join(elements) + "),"
    if len(inline) <= 88:
        return inline
    return f"{indent}(\n" + "".join(f"{indent}    {element},\n" for element in elements) + f"{indent}),"


def _rest_tests(n: dict[str, str], upstreams: list[_Upstream]) -> str:
    """The generated REST tests: `httpx.MockTransport` with real assertions, no socket opened."""
    sid = n["spec_id"]
    clients = sorted({upstream.client for upstream in upstreams})
    guarded = any(param.place == "path" for upstream in upstreams for operation in upstream.operations for param in operation.params)
    rows: list[str] = []
    guard_rows: list[str] = []
    for upstream in upstreams:
        for operation in upstream.operations:
            args, query, body = _sample(operation)
            path = operation.path
            for param in operation.params:
                if param.place == "path":
                    path = path.replace("{" + param.wire + "}", "1")
            rows.append(
                _row(
                    "    ",
                    [
                        upstream.client,
                        json.dumps(operation.name),
                        json.dumps(operation.method.lower()),
                        json.dumps(path),
                        _py_literal(args),
                        _py_literal(query),
                        _py_literal(body) if body is not None else "None",
                    ],
                )
            )
            if any(param.place == "path" for param in operation.params):
                empty = {
                    param.name: "" if param.place == "path" else _SAMPLES.get(param.type, "x")
                    for param in operation.params
                }
                guard_rows.append(_row("    ", [upstream.client, json.dumps(operation.name), _py_literal(empty)]))
    text = (
        f'"""Tests of the {n["Display"]} client logic. SDK behavior is tested by the SDK plugin."""\n\n'
        "import json\n\n"
        "import httpx\n"
        "import pytest\n"
    )
    if guarded:
        text += "from scion_sdk.exceptions import RefusalError\n\n"
    text += f"from {n['pkg']}.api_client import " + ", ".join(clients) + "\n"
    if guarded:
        text += f"from {n['pkg']}.connector_contracts import CONTRACTS\n"
    text += (
        f'\nBASE = "{_TEST_BASE}"\n\n\n'
        "def _client(handler):\n"
        '    """A client over the mock transport: no test opens a socket."""\n'
        "    return httpx.Client(base_url=BASE, transport=httpx.MockTransport(handler))\n\n\n"
        "# (client class, method, HTTP verb, path as sent, arguments, query, body)\n"
        "OPERATIONS = (\n" + "\n".join(rows) + "\n)\n\n\n"
        f"# spec: {sid}-R001\n"
        f'@pytest.mark.spec("{sid}-R001")\n'
        '@pytest.mark.parametrize("case", OPERATIONS)\n'
        "def test_each_operation_calls_its_endpoint(case):\n"
        "    client, name, verb, path, args, query, body = case\n"
        "    calls = []\n\n"
        "    def handler(request):\n"
        "        calls.append(request)\n"
        '        return httpx.Response(200, json={"id": "1"})\n\n'
        "    getattr(client(_client(handler)), name)(**args)\n"
        "    (request,) = calls\n"
        "    assert request.method == verb.upper()\n"
        "    assert request.url.path == path\n"
        "    assert dict(request.url.params) == query\n"
        "    if body is None:\n"
        '        assert request.content == b""\n'
        "    else:\n"
        "        assert json.loads(request.content) == body\n"
    )
    if guarded:
        text += (
            "\n\n# (client class, method, arguments with the path argument empty)\n"
            "GUARDED = (\n" + "\n".join(guard_rows) + "\n)\n\n\n"
            f"# spec: {sid}-R002\n"
            f'@pytest.mark.spec("{sid}-R002")\n'
            '@pytest.mark.parametrize("case", GUARDED)\n'
            "def test_an_empty_id_refuses_with_not_found(case):\n"
            "    client, name, args = case\n"
            "    declared = {\n"
            "        refusal.code\n"
            "        for contract in CONTRACTS\n"
            "        for step in contract.steps\n"
            "        for refusal in step.refusals\n"
            "    }\n"
            '    assert "NOT_FOUND" in declared\n'
            "    calls = []\n\n"
            "    def handler(request):\n"
            "        calls.append(request)\n"
            '        return httpx.Response(200, json={"id": "1"})\n\n'
            "    with pytest.raises(RefusalError) as error:\n"
            "        getattr(client(_client(handler)), name)(**args)\n"
            f"    {n['refusal_assert']}\n"
            "    assert calls == []\n"
        )
    return text


def _cli_tests(n: dict[str, str], clis: list[_Cli]) -> str:
    """The generated CLI tests: a fake executable per CLI asserts the vector, the bound, the sandbox and the artifacts."""
    sid = n["spec_id"]
    first_cli = clis[0]
    first = first_cli.vectors[0]
    argv_fake = 'printf "%s\\n" "$@" > "$RECORD_PATH"'
    destructive = [(cli, vector) for cli in clis for vector in cli.vectors if vector.destructive]
    parts = [
        f'"""Tests of the {n["Display"]} CLI vectors. SDK behavior is tested by the SDK plugin."""\n',
        "from pathlib import Path\n\n"
        "import pytest\n"
        "from scion_sdk.exceptions import RefusalError\n\n"
        f"from {n['pkg']}.api_client import Api\n\n\n"
        "def _fake(tmp_path: Path, body: str, name: str) -> str:\n"
        '    """A fake executable that runs `body` as a shell script."""\n'
        '    script = tmp_path / name\n'
        '    script.write_text("#!/bin/sh\\n" + body + "\\n", encoding="utf-8")\n'
        "    script.chmod(0o755)\n"
        "    return str(script)",
    ]
    calls = {vector.name: f"Api().{vector.name}(" + ", ".join(['"x"'] * len(vector.arguments)) + ")" for cli in clis for vector in cli.vectors}
    for cli in clis:
        parts += [
            "",
            "",
            f"# spec: {sid}-R001",
            f'@pytest.mark.spec("{sid}-R001")',
            f"def test_each_{cli.key}_vector_calls_its_cli(tmp_path, monkeypatch):",
            '    record = tmp_path / "argv.txt"',
            '    monkeypatch.setenv("RECORD_PATH", str(record))',
            _setenv("    ", cli.command_env, argv_fake, f"fake-{cli.key}"),
        ]
        for vector in cli.vectors:
            parts += [
                f"    {calls[vector.name]}",
                f"    assert record.read_text().splitlines() == {json.dumps(_vector_tokens(vector))}",
            ]
    last = first_cli.vectors[-1]
    parts += [
        "",
        "",
        f"# spec: {sid}-R001",
        f'@pytest.mark.spec("{sid}-R001")',
        "def test_the_run_is_bounded_by_the_timeout_setting(tmp_path, monkeypatch):",
        _setenv("    ", first_cli.command_env, "sleep 30", "fake-cli"),
        f'    monkeypatch.setenv("{first_cli.timeout_env}", "1")',
        "    with pytest.raises(RefusalError) as error:",
        f"        {calls[last.name]}",
        '    assert error.value.reason == "TIMEOUT"',
        "",
        "",
        f"# spec: {sid}-R001",
        f'@pytest.mark.spec("{sid}-R001")',
        "def test_the_run_is_sandboxed_and_the_sandbox_is_cleaned(tmp_path, monkeypatch):",
        '    record = tmp_path / "sandbox.txt"',
        '    monkeypatch.setenv("RECORD_PATH", str(record))',
        _setenv("    ", first_cli.command_env, 'pwd > "$RECORD_PATH"', "fake-cli"),
        f"    {calls[last.name]}",
        "    sandbox = Path(record.read_text().strip())",
        "    assert sandbox != Path.cwd()",
        "    assert not sandbox.exists()",
    ]
    body = "printf raw > result.raw"
    if first.inputs:
        body = "; ".join(f"cat {file} > \"$RECORD_PATH\"" for file in first.inputs)
        body += "; " + "; ".join(f"printf raw > {file}.raw" for file in first.inputs)
    parts += [
        "",
        "",
        f"# spec: {sid}-R001",
        f'@pytest.mark.spec("{sid}-R001")',
        "def test_artifacts_are_collected_from_the_sandbox(tmp_path, monkeypatch):",
        '    record = tmp_path / "input.txt"',
        '    monkeypatch.setenv("RECORD_PATH", str(record))',
        _setenv("    ", first_cli.command_env, body, "fake-cli"),
        f"    result = {calls[first.name]}",
    ]
    if first.inputs:
        parts += ['    assert record.read_text() == "x"']
    expected = {f"{file}.raw": "raw" for file in first.inputs} or {"result.raw": "raw"}
    pairs = [f"{json.dumps(key)}: {json.dumps(value)}" for key, value in expected.items()]
    parts += _collection("    ", 'assert result["artifacts"] == {', pairs, "}")
    for cli, vector in destructive:
        tool = f"{n['short_snake']}_{vector.name}"
        arguments = {argument: "x" for argument in vector.arguments}
        parts += [
            "",
            "",
            f"# spec: {sid}-R004",
            f'@pytest.mark.spec("{sid}-R004")',
            "async def test_a_destructive_vector_is_confirmed_before_the_run(tmp_path, monkeypatch):",
            "    from fastmcp import Client, FastMCP",
            f"    from {n['pkg']}.tools import register_cli_tools",
            '    monkeypatch.delenv("SCION_ALLOW_DESTRUCTIVE", raising=False)',
            '    record = tmp_path / "argv.txt"',
            '    monkeypatch.setenv("RECORD_PATH", str(record))',
            _setenv("    ", cli.command_env, argv_fake, f"fake-{cli.key}"),
            f'    mcp = FastMCP("{n["short"]}")',
            "    register_cli_tools(mcp)",
            "    async with Client(mcp) as client:",
            f"        refused = await client.call_tool({json.dumps(tool)}, {json.dumps({**arguments, 'confirm': False})})",
            '        assert refused.data["cancelled"] is True',
            "        assert not Path(record).exists()",
            f"        await client.call_tool({json.dumps(tool)}, {json.dumps({**arguments, 'confirm': True})})",
            f"    assert record.read_text().splitlines() == {json.dumps(_vector_tokens(vector))}",
        ]
    parts.append("")
    return "\n".join(parts)


def _vector_tokens(vector: _Vector) -> list[str]:
    """The argv the vector sends with the sample argument values the test passes."""
    out: list[str] = []
    for token in vector.args:
        held = re.fullmatch(r"\{([a-z][a-z0-9]*(_[a-z0-9]+)*)\}", token)
        out.append("x" if held else token)
    return out


def _ontology_test(n: dict[str, str], model: dict[str, Any]) -> str:
    """The generated ontology test: every join property exists with a declared core-class range."""
    sid = n["spec_id"]
    pairs = [(prop.name, prop.local) for prop in model["properties"]]
    return (
        f'"""Tests of the generated ontology: every join property exists with a core-class range."""\n\n'
        "from pathlib import Path\n\n"
        "import pytest\n"
        "from rdflib import OWL, RDF, RDFS, Graph\n\n"
        f'PKG = Path(__file__).resolve().parents[1] / "{n["pkg"]}"\n\n'
        f'PACK = "https://knuckles-team.github.io/ontology/connector/{n["short"]}#"\n'
        'CORE = "https://knuckles-team.github.io/ontology/core#"\n\n'
        "# (property, range) local names of the fleet joins the spec states.\n"
        "JOINS = (\n"
        + "".join(f"    ({json.dumps(name)}, {json.dumps(core)}),\n" for name, core in pairs)
        + ")\n\n\n"
        f"# spec: {sid}-R003\n"
        f'@pytest.mark.spec("{sid}-R003")\n'
        "def test_the_join_properties_exist_with_core_ranges():\n"
        "    graph = Graph()\n"
        f'    graph.parse(PKG / "ontology" / "{n["short"]}.ttl", format="turtle")\n'
        "    types = {str(s): str(o) for s, o in graph.subject_objects(RDF.type)}\n"
        "    ranges = {str(s): str(o) for s, o in graph.subject_objects(RDFS.range)}\n"
        "    for name, core in JOINS:\n"
        "        prop = PACK + name\n"
        "        assert types.get(prop) == str(OWL.ObjectProperty), name\n"
        "        assert ranges.get(prop) == CORE + core, name\n"
    )


def _skill(n: dict[str, str], model: dict[str, Any]) -> str:
    """The operations skill: the served tools, grouped by upstream or vector."""
    lines = [
        "---",
        f"name: {n['short']}-operations",
        "skill_type: skill",
        "domain: connector",
        f"description: Operate {n['Display']} through its MCP tools. Use when reading or changing {n['Display']} records.",
        "---",
        "",
        f"# {n['Display']} operations",
        "",
        "Read before you change. Ask for approval before any write; delete only after the user confirms.",
    ]
    for upstream in model["upstreams"]:
        lines += ["", f"## {upstream.prefix.replace('_', ' ').title()}"]
        lines.append("Each tool serves its resource through a `method` parameter: read with GET, and a destructive method asks for confirmation before it runs.")
        for tool in served_tools(upstream.operations, prefix=upstream.prefix):
            serves = "; ".join(
                f"`{served.operation.operation_id}` ({served.operation.method})" for served in tool.operations
            )
            lines.append(f"- `{tool.name}`: methods {', '.join(tool.methods)}; serves {serves}.")
    if model["vectors"]:
        lines += ["", "## Vectors"]
        for vector in model["vectors"]:
            mark = " Destructive: the run is confirmed before it happens." if vector.destructive else ""
            lines.append(f"- `{n['short_snake']}_{vector.name}`: {_clean(vector.summary)}.{mark}")
    return "\n".join(lines) + "\n"


def _prompt_docs(n: dict[str, str], model: dict[str, Any]) -> dict[str, str]:
    """The operator and steward prompts: the served tools, the declared reads and the approval rule."""
    tools: list[str] = []
    approval: list[str] = []
    for upstream in model["upstreams"]:
        by_id = {operation.name: operation for operation in upstream.operations}
        for tool in served_tools(upstream.operations, prefix=upstream.prefix):
            tools.append(tool.name)
            if any(by_id[served.operation.operation_id].risk in ("write", "destructive") for served in tool.operations):
                approval.append(tool.name)
    tools += [f"{n['short_snake']}_{vector.name}" for vector in model["vectors"]]
    approval += [
        f"{n['short_snake']}_{vector.name}"
        for vector in model["vectors"]
        if vector.destructive or vector.name.split("_", 1)[0] not in READ_TOKENS
    ]
    reads = [upstream.source_id for upstream in model["upstreams"] if upstream.source_id]
    serves = model["records"][0].cls
    outputs = ["The records as read, with their ids."] if model["upstreams"] else ["The run result and its artifacts."]
    docs: dict[str, str] = {}
    for name, kind, role, goal in (
        ("operator", "operator", f"{n['Display']} operator", f"Use the {n['Display']} tools safely."),
        ("steward", "business-role", f"{n['Display']} record steward", f"Keep every {n['Display']} record accurate and current."),
    ):
        agent: dict[str, Any] = {
            "kind": kind,
            "tools": tools,
            "skills": [f"{n['short']}-operations"],
            "data": {"reads": reads, "writes": reads},
            "guardrails": {
                "approval_required": approval,
                "never": ["Change or delete a record the user has not confirmed."],
            },
            "outputs": outputs,
        }
        if kind == "business-role":
            agent["business_role"] = "steward"
        docs[f"{n['pkg']}/prompts/{n['short']}-{name}.json"] = json.dumps(
            {
                "title": f"{n['Display']} {name}" if name == "operator" else f"{n['Display']} record steward",
                "description": f"Operate the {n['Display']} connector."
                if name == "operator"
                else f"Keep {n['Display']} records correct.",
                "identity": {"role": role, "goal": goal},
                "metadata": {"topic": n["short"]},
                "prompt_version": "1",
                "serves": serves,
                "agent": agent,
            },
            indent=2,
        )
    return {path: text + "\n" for path, text in docs.items()}


def _readme(n: dict[str, str], model: dict[str, Any]) -> str:
    """The README in the fleet structure: the tools and the settings the tree really serves."""
    import scaffold_readme

    rows: list[tuple[str, str]] = []
    for upstream in model["upstreams"]:
        by_id = {operation.name: operation for operation in upstream.operations}
        for tool in served_tools(upstream.operations, prefix=upstream.prefix):
            serves = "; ".join(
                f"`{served.operation.operation_id}`" for served in tool.operations
            )
            rows.append((f"`{tool.name}`", f"Methods {', '.join(tool.methods)}; serves {serves}."))
    rows += [(f"`{n['short_snake']}_{vector.name}`", _clean(vector.summary)) for vector in model["vectors"]]
    config: list[tuple[str, str, str]] = []
    for upstream in model["upstreams"]:
        config.append((f"`{upstream.url_env}`", "Endpoint", f"The {upstream.prefix} API base URL."))
        if upstream.auth == "bearer":
            config.append((f"`{upstream.token_env}`", "Credential (server-side only)", "The bearer token the SDK sends; replace the scheme in `auth.py` to match the provider."))
        if upstream.auth == "api-key":
            slot = "header" if upstream.key_header else "query parameter"
            config.append((f"`{upstream.token_env}`", "Credential (server-side only)", f"The API key the SDK sends in the {slot}; the getter refuses with `API_KEY_MISSING` when it is absent."))
    for cli in model["clis"]:
        config.append((f"`{cli.command_env}`", "Executable", f"The {cli.command} executable; unset uses the brief's default."))
        config.append((f"`{cli.timeout_env}`", "Seconds", "The bound of one run; expired runs are killed with a typed refusal."))
    overview = (
        f"The connector serves the {n['Display']} API over MCP as the SDK's condensed surface: one tool per resource with a `method` parameter, one prefix per upstream. "
        "The SDK serves everything over MCP: tools, prompts, skills, ontology resources and the "
        "data-source declaration (`connector://resources`)."
        if model["upstreams"]
        else f"The connector serves the {n['Display']} CLI vectors over MCP, one tool per vector: every run is bounded, "
        "sandboxed and collects its artifacts. The SDK serves everything over MCP: tools, prompts, "
        "skills, ontology resources and the data-source declaration (`connector://resources`)."
    )
    declared = scaffold_readme.sources(n["_sources"])
    if declared:
        data = (
            f"Declared in `{n['pkg']}/connector_sources.py` and served as `connector://resources`.\n\n"
            + scaffold_readme._table(
                ("Source", "Tool", "Record type"),
                [(f"`{sid}`", f"`{tool}`", f"`{record}`") for sid, tool, record in declared],
            )
        )
    else:
        data = f"This connector declares no ingest stream; map a read in `{n['pkg']}/connector_sources.py` to declare one."
    tools_intro = (
        "The SDK serves the condensed surface: one tool per resource, named `<prefix>_<resource>`, with a `method` parameter, one prefix per upstream. "
        "GET reads, writes go through the SDK's write mechanism, and DELETE asks for confirmation."
        if model["upstreams"]
        else f"The SDK serves one tool per vector, named `{n['short_snake']}_<vector>`; a destructive vector is confirmed before it runs."
    )
    return (
        f"# {n['fleet']}\n\n"
        f"![PyPI - Version](https://img.shields.io/pypi/v/{n['fleet']})\n"
        f"![PyPI - License](https://img.shields.io/pypi/l/{n['fleet']})\n"
        f"![GitHub last commit](https://img.shields.io/github/last-commit/Knuckles-Team/{n['fleet']})\n\n"
        f"> MCP connector for {n['Display']}.\n\n"
        f"## Overview\n\n{overview}\n\n"
        f"## Tools\n\n{tools_intro}\n\n"
        + scaffold_readme._table(("Tool", "What it does"), rows)
        + f"\n\n## Data sources\n\n{data}\n\n"
        "## Installation\n\n"
        "```bash\n"
        f"pip install {n['fleet']}\n"
        f"{n['fleet']} --transport stdio\n"
        "```\n\n"
        f"For HTTP, `{n['fleet']} --transport streamable-http --host 0.0.0.0 --port 8000`. "
        "The connector is also published as a container image by the shared release pipeline.\n\n"
        "## Configuration\n\n"
        + scaffold_readme._table(("Variable", "Kind", "Meaning"), config)
        + "\n\nTransport, auth, TLS profile, retries and credential rotation are SDK components; "
        "see the scion-sdk documentation for the inherited `SCION_*` and `MCP_*` variables.\n\n"
        "## Specifications\n\n"
        f"Every behavior is a row in `specs/{n['fleet']}/` with a bound test (`specs/README.md` indexes the specs). "
        "Status is computed, never written. `specs/{fleet}/research.md` ends with a `Reviewer:` line that reads "
        "`pending` until a different agent has run the `spec-red-team` skill.\n".replace("{fleet}", n["fleet"])
        + "\n## Development\n\n"
        "```bash\nuv sync --all-extras\nuv run pytest\nuvx pre-commit run --all-files\n```\n\n"
        "`AGENTS.md` holds the contributor guidance, the spec-driven flow and the release steps (bump first, tag last).\n\n"
        "## License\n\nMIT. See `LICENSE`.\n"
    )


# --- The tree and the write path -------------------------------------------------------


def tree(brief: dict[str, Any], catalog: Path | None = None, workspace: Path | None = None) -> dict[str, str]:
    """Every generated file as relative path -> text, from one validated brief.

    Before the brief renders, the overlap search refuses a connector the fleet
    already covers (US-CONNECTOR-BUILDER-R020.9) and the two name lookups refuse
    a taken or uncheckable name (US-CONNECTOR-BUILDER-R020.2).
    """
    declared = load_catalog(catalog)
    n = _names(brief)
    model = _model(brief, n, declared)
    require_free(workspace, str(brief["name"]), tuple(record.cls for record in model["records"]))
    _check_fleet(n["fleet"])
    cli = not model["upstreams"]
    n["clients"] = "Api" if cli else ", ".join(upstream.client for upstream in model["upstreams"])
    n["joins"] = str(len(model["joins"]))
    n["cross_section"] = _cross_section(n, model["joins"])
    n["_sources"] = _sources(n, model["upstreams"])
    pkg, fleet = n["pkg"], n["fleet"]
    deps = [f'"scion-sdk[mcp]>={SDK_FLOOR},<{SDK_CAP}"', f'"rdflib>={RDFLIB_FLOOR}"']
    if not cli:
        deps.insert(1, f'"httpx>={HTTPX_FLOOR}"')
    pyproject = PYPROJECT.format(**n).replace(
        f'dependencies = ["scion-sdk[mcp]>={SDK_FLOOR},<{SDK_CAP}"]',
        "dependencies = [" + ", ".join(deps) + "]",
    )
    manifests = None if cli else [(upstream.prefix, upstream.operations) for upstream in model["upstreams"]]
    files: dict[str, str] = {
        "pyproject.toml": pyproject,
        "AGENTS.md": AGENTS.format(**n),
        "CLAUDE.md": CLAUDE_MD,
        ".pre-commit-config.yaml": PRECOMMIT,
        ".github/spec-dashboard.json": SPEC_DASHBOARD.format(**n),
        "docs/index.md": DOCS_INDEX.format(**n),
        f"{pkg}/__init__.py": _init(
            n,
            ["Api"] if cli else [upstream.client for upstream in model["upstreams"]],
            ["get_client"] if cli else [upstream.getter for upstream in model["upstreams"]],
            [n["short_snake"]] if cli else [upstream.prefix for upstream in model["upstreams"]],
            manifests,
        ),
        f"{pkg}/__main__.py": MAIN,
        f"{pkg}/api_client.py": _cli_api_client(n, model["clis"]) if cli else _rest_api_client(n, model["upstreams"]),
        f"{pkg}/auth.py": _cli_auth(n) if cli else _rest_auth(n, model["upstreams"]),
        f"{pkg}/connector_sources.py": n["_sources"],
        f"{pkg}/connector_contracts.py": _contracts(n, model),
        f"{pkg}/skills/{n['short']}-operations/SKILL.md": _skill(n, model),
        f"{pkg}/skills/{fleet}-development/SKILL.md": DEVELOPMENT_SKILL.format(**n),
        f"{pkg}/ontology/{n['short']}.ttl": _ontology(n, model),
        "tests/test_api_client.py": _cli_tests(n, model["clis"]) if cli else _rest_tests(n, model["upstreams"]),
        "tests/test_ontology.py": _ontology_test(n, model),
        ".specify/memory/constitution.md": CONSTITUTION.format(**n),
        "specs/README.md": f"# Specifications\n\n- [`{n['spec_id']}`]({fleet}/spec.md) — {n['Display']} connector tools.\n",
        ".gitignore": "# Spec status is computed at read time, never committed.\nspecs/*/status.json\n",
    }
    if cli:
        files[f"{pkg}/tools.py"] = _cli_tools(n, model["clis"])
    out = dict(files)
    out[".github/workflows/connector.yml"] = connector_workflow()
    out["LICENSE"] = license_text()
    out["pytest.ini"] = PYTEST_INI
    out.update(_prompt_docs(n, model))
    import scaffold_complete

    for key in [k for k in out if k.startswith(f"{pkg}/prompts/")]:
        doc = json.loads(out[key])
        agent = doc.pop("agent")
        directive = scaffold_complete.agent_directive(doc["identity"]["role"], doc["identity"]["goal"], agent)
        out[key] = json.dumps({**doc, "instructions": {"core_directive": directive}, "agent": agent}, indent=2) + "\n"
    contracts = out[f"{pkg}/connector_contracts.py"]
    if len(contracts.splitlines()) > CONTRACTS_CAP:
        raise BriefError(
            "BRIEF_CONTRACTS_OVER_CAP",
            f"the contracts module holds {len(contracts.splitlines())} lines; the KISS cap is {CONTRACTS_CAP}",
        )
    import scaffold_rows

    rows = scaffold_rows.brief_rows(
        n,
        any(param.place == "path" for upstream in model["upstreams"] for operation in upstream.operations for param in operation.params),
        len(model["joins"]),
        max(1, len(model["upstreams"])),
        cli,
        tuple(item.key for item in model["clis"]),
        tuple(item.timeout_env for item in model["clis"]),
    )
    notes = [
        (
            "Brief",
            "The operations, the record classes and the fleet joins come from the connector brief; "
            "the ontology parents come from the declared catalog of the pinned medulla release.",
        )
    ]
    for name, text in scaffold_rows.spec_files(n, out, "brief", rows, notes, cli=cli).items():
        out[f"specs/{fleet}/{name}"] = text
    out["README.md"] = _readme(n, model)
    check_ontologies(out, declared)
    return dict(sorted(out.items()))


def scaffold(brief_path: Path, output_dir: Path, catalog: Path | None = None, workspace: Path | None = None) -> tuple[str, list[Path]]:
    """Generate the whole repository from one brief; never overwrite an existing file."""
    brief = load(brief_path)
    files = tree(brief, catalog, workspace)
    fleet = str(brief["name"]) + "-connector"
    written: list[Path] = []
    for rel, text in files.items():
        path = output_dir / fleet / rel
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        written.append(path)
    return fleet, written

