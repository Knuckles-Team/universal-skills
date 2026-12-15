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

import fnmatch
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the scaffold_* helper modules

from api_surface import DESTRUCTIVE_TOKENS, Operation, SurfaceError, extract_recorded, snake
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
from scaffold_standard import GITIGNORE, PYTEST_INI, TEST_EXTRA, connector_workflow, license_text, refusal_fields
from scaffold_surface import LINE_LIMIT, _clean, _field, _method, py_literal, tool_name

#: The two lookups the naming rule names: the public package index and the
#: organization repositories (PIPE-CONNSPEC-R192).
PYPI_URL = "https://pypi.org/pypi/{fleet}/json"
ORG_URL = "https://api.github.com/repos/Knuckles-Team/{fleet}"

#: Where a generated repository commits the brief it was generated from (US-CONNECTOR-BUILDER-R023).
BRIEF_PATH = "connector/brief.yml"
#: The files the generator renders, one path per line of a JSON list: regeneration removes the
#: ones it no longer renders and never a file that is not listed (US-CONNECTOR-BUILDER-R036).
MANIFEST_PATH = "connector/generated.json"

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
DEFUSEDXML_FLOOR = "0.7.1"

#: The samples of the generated tests: one value per argument type.
_SAMPLES = {"str": "x", "int": 1, "float": 1.0, "bool": True, "list[Any]": [], "dict[str, Any]": {}, "Any": "x"}
#: The reserved host the generated tests bind their mocked client to.
_TEST_BASE = "https://provider.invalid"

#: The refusal "when" texts the REST contracts and the generated client share
#: (US-CONNECTOR-BUILDER-R020.11): every step declares them and every code the
#: steps declare is one the client can produce.
_REST_REFUSAL_WHEN = {
    "AUTH_FAILED": "the upstream refused the credential",
    "INVALID_ARGUMENT": "the upstream refused the arguments",
    "NOT_FOUND": "no record has the id",
    "RATE_LIMITED": "the upstream rate limited the call",
    "TIMEOUT": "the call exceeded its bound",
    "UPSTREAM_UNAVAILABLE": "the upstream is unreachable",
}
#: The refusal "when" texts the CLI vector contracts and the generated client share.
_CLI_REFUSAL_WHEN = {
    "CLI_NOT_FOUND": "the executable is not on PATH",
    "INVALID_ARGUMENT": "an argument is empty",
    "TIMEOUT": "the run exceeded its bound",
    "REPORT_INVALID": "the report is missing or unreadable",
    "OUTPUT_INVALID": "the run wrote stdout that is no JSON",
}


def _raise_refusal(indent: str, code: str, message: str, chained: bool = False) -> list[str]:
    """A `raise RefusalError(code, message)` in the shapes ruff-format keeps at `indent`; `chained`
    ends it with `from None` (the two shapes `_cli_api_client`'s timeout raise already use)."""
    tail = " from None" if chained else ""
    one = f'{indent}raise RefusalError("{code}", "{message}"){tail}'
    if len(one) <= 88:
        return [one]
    return [f"{indent}raise RefusalError(", f'{indent}    "{code}", "{message}"', f"{indent}){tail}"]


def _argument_call(indent: str, argument: str) -> list[str]:
    """The `_require_argument` call at `indent`, in the three shapes ruff-format keeps."""
    literal = json.dumps(argument)
    inline = f"{indent}_require_argument({argument}, {literal})"
    if len(inline) <= 88:
        return [inline]
    args = f"{indent}    {argument}, {literal}"
    if len(args) <= 88:
        return [f"{indent}_require_argument(", args, f"{indent})"]
    return [f"{indent}_require_argument(", f"{indent}    {argument},", f"{indent}    {literal},", f"{indent})"]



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

#: A declarative argument guard (US-CONNECTOR-BUILDER-R027): a numeric range, an enum membership
#: or a bounding-box area limit. A violation refuses with INVALID_ARGUMENT before any request.
_GUARD = {
    "type": "object",
    "required": ["arg"],
    "additionalProperties": False,
    "properties": {
        "arg": {"type": "string", "pattern": "^[a-z][a-z0-9]*(_[a-z0-9]+)*$"},
        "min": {"type": "number"},
        "max": {"type": "number"},
        "enum": {"type": "array", "minItems": 1, "items": {"type": ["string", "integer"]}},
        "bbox_max_area": {"type": "number", "exclusiveMinimum": 0},
    },
    "oneOf": [
        {"anyOf": [{"required": ["min"]}, {"required": ["max"]}], "not": {"anyOf": [{"required": ["enum"]}, {"required": ["bbox_max_area"]}]}},
        {"required": ["enum"], "not": {"anyOf": [{"required": ["min"]}, {"required": ["max"]}, {"required": ["bbox_max_area"]}]}},
        {"required": ["bbox_max_area"], "not": {"anyOf": [{"required": ["min"]}, {"required": ["max"]}, {"required": ["enum"]}]}},
    ],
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
        "response": {"type": "object"},
        "content_type": {"enum": ["application/json", "text/csv", "text/plain"]},
        "header": {
            "type": "object",
            "minProperties": 1,
            "additionalProperties": False,
            "properties": {
                "skip": {"type": "integer", "minimum": 1},
                "match": {"type": "string", "minLength": 1},
                "stop": {"type": "string", "minLength": 1},
            },
            "not": {"required": ["skip", "match"]},
        },
        "columns": {
            "type": "object",
            "propertyNames": {"pattern": "^[A-Za-z0-9_ ./-]+$"},
            "additionalProperties": {"enum": ["str", "int", "float", "bool"]},
        },
        "guards": {"type": "array", "minItems": 1, "items": _GUARD},
    },
}

#: A field path into a response body: dotted keys, `[]` after a key that holds a list.
_FIELD_PATH = r"^[A-Za-z0-9_$-]+(\[\])?(\.[A-Za-z0-9_$-]+(\[\])?)*$"

#: One link edge of a source (US-CONNECTOR-BUILDER-R046): the shared key contract, the role the
#: record takes in it, and where the key is read from (a dotted path, or a list-entry selector
#: `field[key=value].leaf`); `key_namespace` names the emitting system for a namespaced key.
_EDGE = {
    "type": "object",
    "required": ["contract", "role", "target"],
    "additionalProperties": False,
    "properties": {
        "contract": {"type": "string", "pattern": "^[a-z][a-z0-9-]{0,63}$"},
        "role": {"enum": ["anchor", "peer", "reference"]},
        "target": {"type": "string", "minLength": 1},
        "key_namespace": {"type": "string", "pattern": "^[a-z][a-z0-9_-]{0,31}$"},
    },
}

#: One record source of an upstream (US-CONNECTOR-BUILDER-R020.16 and R020.17).
_SOURCE = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "record": _RECORD,
        "list_operation": {"type": "string", "pattern": "^[a-z][a-z0-9]*(_[a-z0-9]+)*$"},
        "id_field": {"type": "string", "pattern": "^[A-Za-z][A-Za-z0-9_]*$"},
        "fields": {
            "type": "object",
            "minProperties": 1,
            "propertyNames": {"pattern": "^[A-Za-z][A-Za-z0-9_]*$"},
            "additionalProperties": {"type": "string", "pattern": _FIELD_PATH},
        },
        "records_path": {"type": "string", "pattern": _FIELD_PATH},
        "edges": {"type": "array", "minItems": 1, "items": _EDGE},
        "instances": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["name"],
                "additionalProperties": False,
                "properties": {
                    "name": {"type": "string", "pattern": "^" + _PREFIX_RE.pattern + "$"},
                    "base_url_env": {"type": "string", "pattern": "^[A-Z][A-Z0-9_]*$"},
                },
            },
        },
    },
}

_UPSTREAM = {
    "type": "object",
    "required": ["prefix", "auth", "record", "operations"],
    "additionalProperties": False,
    "properties": {
        "prefix": {"type": "string", "pattern": "^" + _PREFIX_RE.pattern + "$"},
        "auth": {"enum": ["none", "bearer", "api_key"]},
        "base_url_env": {"type": "string"},
        "token_env": {"type": "string"},
        "key_param": {"type": "string"},
        "record": _RECORD,
        "sources": {"type": "array", "minItems": 1, "items": _SOURCE},
        "operations": {"type": "array", "minItems": 1, "items": _OPERATION},
    },
}

#: A structured report a test runner writes into the sandbox: one verdict per case, never read
#: from free text (US-CONNECTOR-BUILDER-R029).
_REPORT = {
    "type": "object",
    "required": ["format", "file"],
    "additionalProperties": False,
    "properties": {
        "format": {"enum": ["junit", "json"]},
        "file": {"type": "string", "pattern": "^[A-Za-z0-9_.-]+$"},
        "cases": {"type": "string", "pattern": "^[A-Za-z0-9_]*(\\.[A-Za-z0-9_]+)*$"},
        "name": {"type": "string", "pattern": "^[A-Za-z0-9_]+$"},
        "status": {"type": "string", "pattern": "^[A-Za-z0-9_]+$"},
    },
    "if": {"properties": {"format": {"const": "json"}}},
    "then": {"required": ["name", "status"]},
    "else": {"not": {"anyOf": [{"required": ["cases"]}, {"required": ["name"]}, {"required": ["status"]}]}},
}

_BINARY = {
    "type": "object",
    "required": ["command"],
    "additionalProperties": False,
    "properties": {
        "command": {"type": "string", "minLength": 1},
        "command_env": {"type": "string", "pattern": "^[A-Z][A-Z0-9_]*$"},
    },
}

_VECTOR = {
    "type": "object",
    "required": ["name", "arguments", "args", "record"],
    "additionalProperties": False,
    "properties": {
        "binary": {"type": "string", "pattern": "^" + _PREFIX_RE.pattern + "$"},
        "report": _REPORT,
        "name": {"type": "string", "pattern": "^[a-z][a-z0-9]*(_[a-z0-9]+)*$"},
        "summary": {"type": "string"},
        "arguments": {"type": "array", "items": {"type": "string", "pattern": "^" + _PREFIX_RE.pattern + "$"}},
        "inputs": {"type": "object", "additionalProperties": {"type": "string"}},
        "args": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        "artifacts": {"type": "array", "items": {"type": "string"}},
        "format": {"enum": ["json"]},
        "records_path": {"type": "string", "pattern": _FIELD_PATH},
        "id_field": {"type": "string", "pattern": _FIELD_PATH},
        "record": _RECORD,
        "edges": {"type": "array", "minItems": 1, "items": _EDGE},
    },
}

_CLI = {
    "type": "object",
    "required": ["vectors"],
    "additionalProperties": False,
    "oneOf": [{"required": ["command"]}, {"required": ["binaries"]}],
    "properties": {
        "command": {"type": "string", "minLength": 1},
        "command_env": {"type": "string"},
        "binaries": {"type": "object", "minProperties": 1, "propertyNames": {"pattern": "^" + _PREFIX_RE.pattern + "$"}, "additionalProperties": _BINARY},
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

#: The package description (US-CONNECTOR-BUILDER-R020.15): one sentence on one line, no quote or
#: backslash (it lands inside a TOML string), and never the placeholder the builder used to write.
_DESCRIPTION = {
    "type": "string",
    "minLength": 20,
    "maxLength": 240,
    "pattern": r'^[^\n"\\]+\.$',
    "not": {"pattern": "^MCP connector for "},
}

SCHEMA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "connector brief",
    "type": "object",
    "required": ["name", "summary", "description", "kind", "joins"],
    "additionalProperties": False,
    "properties": {
        "name": {"type": "string", "pattern": "^" + _NAME_RE.pattern + "$"},
        "summary": {"type": "string", "minLength": 10},
        "description": _DESCRIPTION,
        "kind": {"enum": ["rest", "cli", "mixed"]},
        "upstreams": {"type": "array", "minItems": 1, "items": _UPSTREAM},
        "cli": _CLI,
        "joins": {"type": "array", "minItems": 3, "items": _JOIN},
    },
    "allOf": [
        {"if": {"properties": {"kind": {"const": "rest"}}}, "then": {"required": ["upstreams"]}},
        {"if": {"properties": {"kind": {"const": "cli"}}}, "then": {"required": ["cli"]}},
        {"if": {"properties": {"kind": {"const": "mixed"}}}, "then": {"required": ["upstreams", "cli"]}},
    ],
}


def _check_id_fields(raw: dict[str, Any], path: Path) -> None:
    """A source's `id_field` names a key of its `fields` map (US-CONNECTOR-BUILDER-R035): the map
    gives the response path the id is read from, so a name outside it points nowhere."""
    for index, upstream in enumerate(raw.get("upstreams") or []):
        for position, source in enumerate(upstream.get("sources") or []):
            fields = source.get("fields")
            if fields is not None and source.get("id_field", "id") not in fields:
                raise BriefError(
                    "BRIEF_INVALID",
                    f"{path}/upstreams/{index}/sources/{position}/id_field: {source.get('id_field', 'id')!r} is not a key of the fields map",
                )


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
    _check_id_fields(raw, path)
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
    key_param: str | None
    record: _Record
    operations: list[Operation]


@dataclass(frozen=True)
class _Vector:
    """One CLI argument vector: one bounded, sandboxed method and its record."""

    name: str
    summary: str
    arguments: tuple[str, ...]
    inputs: dict[str, str]
    args: tuple[str, ...]
    artifacts: tuple[str, ...]
    record: _Record
    binary: str | None = None
    report: tuple[str, ...] | None = None
    format: str | None = None
    records_path: str | None = None
    id_field: str | None = None
    edges: tuple[dict[str, str], ...] = ()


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


@dataclass(frozen=True)
class _Source:
    """One declared record source of an upstream (US-CONNECTOR-BUILDER-R020.16/17)."""

    record: _Record
    tool: str
    id_field: str
    fields: dict[str, str]
    records_path: str | None
    ids: list[tuple[str, str]]  # (source id, instance environment), one per jurisdiction
    instanced: bool = False
    edges: tuple[dict[str, str], ...] = ()


def _walk(schema: dict[str, Any], path: str) -> dict[str, Any] | None:
    """The response-schema node `path` reaches, or None when the schema does not hold it.

    A node without `properties` declares nothing about its keys and is walked through as
    open; a key the schema lists is followed; a `[]` step needs a list with `items`.
    """
    node = schema
    for step in path.split("."):
        name, listed = (step[:-2], True) if step.endswith("[]") else (step, False)
        properties = node.get("properties")
        if properties is not None:
            if name not in properties:
                return None
            node = properties[name]
        if listed:
            if node.get("type") != "array":
                return None
            node = node.get("items") or {}
    return node


def _edges_of(raw: list[dict[str, Any]] | None, where: str, record_class: str) -> tuple[dict[str, str], ...]:
    """The link edges one source declares (US-CONNECTOR-BUILDER-R046), checked against the SDK's
    link registry: an unknown contract refuses `LINK_CONTRACT_UNKNOWN`, a role or record class the
    contract does not take refuses `LINK_ROLE_CLASS_MISMATCH`, a target that is no field path
    refuses `LINK_EDGE_TARGET_INVALID`, and a namespace the contract does not use is refused."""
    from scion_sdk.links import HAS_LINK_KEY, declaration_problem, get_contract
    from scion_sdk.manifest.edge_path import check_path

    edges: list[dict[str, str]] = []
    for position, entry in enumerate(raw or []):
        at = f"{where}/edges/{position}"
        contract, role = str(entry["contract"]), str(entry["role"])
        try:
            link = get_contract(contract)
        except Exception as exc:  # LinkContractError carries the registry's own code
            raise BriefError(getattr(exc, "code", "LINK_CONTRACT_UNKNOWN"), f"{at}/contract: {exc}") from None
        relationship = HAS_LINK_KEY if role != "reference" else link.reference_relationship
        problem = declaration_problem(contract, role, record_class, relationship)
        if problem is not None:
            raise BriefError(problem.code, f"{at}: {problem}")
        try:
            check_path(str(entry["target"]))
        except ValueError as exc:
            raise BriefError("LINK_EDGE_TARGET_INVALID", f"{at}/target: {exc}") from None
        edge = {"relationship": str(relationship), "target_field": str(entry["target"]), "contract": contract, "role": role}
        if entry.get("key_namespace"):
            edge["key_namespace"] = str(entry["key_namespace"])
        edges.append(edge)
    return tuple(edges)


def _sources_of(raw: dict[str, Any], upstream: _Upstream, where: str, declared: Catalog, n: dict[str, str]) -> list[_Source]:
    """The record sources of one upstream: the brief's `sources:`, or the one default source
    (the first GET read, `id_field` `id`). Each names its listing operation, its id field and
    its record-field -> response-path map, validated against the operation's `response`
    schema when the brief carries one, and repeats once per declared instance."""
    names = {operation.name for operation in upstream.operations}
    first_get = next((operation for operation in upstream.operations if operation.method == "GET"), upstream.operations[0])
    out: list[_Source] = []
    seen: set[str] = set()
    for position, entry in enumerate(raw.get("sources") or [{}]):
        at = f"{where}/sources/{position}"
        record = _record(entry["record"], f"{at}/record", declared) if "record" in entry else upstream.record
        list_name = str(entry.get("list_operation") or first_get.name)
        if list_name not in names:
            raise BriefError("BRIEF_INVALID", f"{at}/list_operation: {list_name!r} is not an operation of {upstream.prefix}")
        id_field = str(entry.get("id_field") or "id")
        fields = {str(key): str(value) for key, value in (entry.get("fields") or {id_field: id_field}).items()}
        if id_field not in fields:
            raise BriefError("BRIEF_INVALID", f"{at}/id_field: {id_field!r} is not a key of the fields map")
        records_path = str(entry["records_path"]) if entry.get("records_path") else None
        schema = next((op.get("response") for op in raw["operations"] if op["name"] == list_name and op.get("response")), None)
        if schema is not None:
            base = _walk(schema, records_path) if records_path else schema
            if base is not None and base.get("type") == "array":
                base = base.get("items") or {}
            if base is None:
                raise BriefError("BRIEF_INVALID", f"{at}/records_path: {records_path!r} is not in the response schema of {list_name}")
            for field, path in fields.items():
                if _walk(base, path) is None:
                    raise BriefError("BRIEF_INVALID", f"{at}/fields/{field}: {path!r} is not in the response schema of {list_name}")
        instances = entry.get("instances") or []
        base_id = f"{upstream.prefix}_{snake(record.cls)}"
        if instances:
            ids = []
            for instance in instances:
                name = str(instance["name"])
                env = str(instance.get("base_url_env") or f"{n['upper']}_{upstream.prefix.upper()}_{name.upper()}_BASE_URL")
                ids.append((f"{base_id}_{name}", env))
        else:
            ids = [(base_id, upstream.url_env)]
        for source_id, _env in ids:
            if source_id in seen:
                raise BriefError("BRIEF_INVALID", f"{at}: the source id {source_id!r} is declared twice")
            seen.add(source_id)
        edges = _edges_of(entry.get("edges"), at, record.cls)
        out.append(_Source(record, tool_name(upstream.prefix, list_name), id_field, fields, records_path, ids, bool(instances), edges))
    return out


def _report_tuple(raw: dict[str, Any] | None) -> tuple[str, ...] | None:
    """The report declaration as the tuple the generated `_run` receives."""
    if not raw:
        return None
    if raw["format"] == "junit":
        return ("junit", str(raw["file"]))
    return ("json", str(raw["file"]), str(raw.get("cases", "")), str(raw["name"]), str(raw["status"]))


def _check_media_and_guards(operation: Operation, where: str) -> None:
    """The documented reply type and the argument guards of one operation must be well formed."""
    if operation.columns and operation.media != "csv":
        raise BriefError("BRIEF_INVALID", f"{where}: {operation.name} declares columns but its content_type is not text/csv")
    header = dict(operation.header)
    if header and operation.media != "csv":
        raise BriefError("BRIEF_INVALID", f"{where}: {operation.name} declares a header but its content_type is not text/csv")
    for key in ("match", "stop"):
        if key in header:
            try:
                re.compile(str(header[key]))
            except re.error as error:
                raise BriefError("BRIEF_INVALID", f"{where}: {operation.name} header {key} is not a regular expression: {error}") from None
    params = {param.name: param for param in operation.params}
    for guard in operation.guards:
        arg = str(guard["arg"])
        if arg not in params:
            raise BriefError("BRIEF_INVALID", f"{where}: {operation.name} guards {arg!r}, which is not one of its arguments")
        kind = params[arg].type
        if "enum" in guard:
            continue
        if "bbox_max_area" in guard:
            if kind != "str":
                raise BriefError("BRIEF_INVALID", f"{where}: {operation.name} guards the box {arg!r}, which must be a string argument")
        elif kind not in ("int", "float"):
            raise BriefError("BRIEF_INVALID", f"{where}: {operation.name} guards the range of {arg!r}, which is not numeric")
        elif "min" in guard and "max" in guard and guard["min"] > guard["max"]:
            raise BriefError("BRIEF_INVALID", f"{where}: {operation.name} guards {arg!r} with a minimum above its maximum")


def _model(brief: dict[str, Any], n: dict[str, str], declared: Catalog) -> dict[str, Any]:
    """The validated brief model: names, operations, records, vectors and joins."""
    name = str(brief["name"])
    if not _NAME_RE.fullmatch(name) or name.endswith("-connector"):
        raise BriefError(
            "NAME_FORMAT",
            f"the brief name {name!r} must be a kebab-case creative name; the scaffold adds the -connector suffix",
        )
    model: dict[str, Any] = {"upstreams": [], "vectors": [], "joins": brief["joins"], "records": [], "properties": []}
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
        key_param = str(raw.get("key_param") or "")
        if raw["auth"] == "api_key" and not key_param:
            raise BriefError(
                "BRIEF_INVALID",
                f"{where}/key_param: an api_key upstream needs the query parameter its key rides in",
            )
        try:
            operations = extract_recorded(raw["operations"])
        except SurfaceError as error:
            raise BriefError("BRIEF_INVALID", f"{where}/operations: {error}") from None
        for operation in operations:
            _check_media_and_guards(operation, f"{where}/operations")
            for param in operation.params:
                if param.place == "query" and param.type not in ("str", "int", "float", "bool"):
                    raise BriefError(
                        "BRIEF_INVALID",
                        f"{where}/operations: {operation.name} takes a {param.type} query argument; "
                        "a query argument is a scalar",
                    )
        record = _record(raw["record"], f"{where}/record", declared)
        model["upstreams"].append(
            _Upstream(
                prefix=prefix,
                client=f"{_camel(prefix)}Api",
                getter=f"get_{prefix}_client",
                url_env=url_env,
                token_env=token_env,
                auth=str(raw["auth"]),
                key_param=key_param or None,
                record=record,
                operations=operations,
            )
        )
        model["records"].append(record)
    for index, raw in enumerate((brief.get("cli") or {}).get("vectors", [])):
        where = f"/cli/vectors/{index}"
        arguments = tuple(str(argument) for argument in raw["arguments"])
        if len(set(arguments)) != len(arguments):
            raise BriefError("BRIEF_INVALID", f"{where}/arguments: an argument is declared twice")
        for argument in arguments:
            if argument.startswith("_") or argument in ("self", "confirm", "action", "params_json"):
                raise BriefError("BRIEF_INVALID", f"{where}/arguments: {argument!r} is not a tool argument")
        vector_name = str(raw["name"])
        if DESTRUCTIVE_TOKENS & set(vector_name.split("_")):
            raise BriefError("BRIEF_INVALID", f"{where}/name: {vector_name!r} would be served as a destructive tool")
        inputs = {str(file): str(argument) for file, argument in (raw.get("inputs") or {}).items()}
        for argument in inputs.values():
            if argument not in arguments:
                raise BriefError("BRIEF_INVALID", f"{where}/inputs: {argument!r} is not one of the arguments")
        for token in raw["args"]:
            for held in re.findall(r"\{([^{}]*)\}", str(token)):
                if held not in arguments:
                    raise BriefError("BRIEF_INVALID", f"{where}/args: {{{held}}} is not one of the arguments")
        binary = str(raw["binary"]) if raw.get("binary") else None
        binaries = n["_binaries"]
        if binaries and binary is None and len(binaries) > 1:
            raise BriefError("BRIEF_INVALID", f"{where}/binary: the brief declares {len(binaries)} binaries; the vector names one")
        if binaries and binary is None:
            binary = next(iter(binaries))
        if binary is not None and binary not in binaries:
            raise BriefError("BRIEF_INVALID", f"{where}/binary: {binary!r} is not one of the brief's binaries")
        report = _report_tuple(raw.get("report"))
        vector_format = str(raw["format"]) if raw.get("format") else None
        records_path = str(raw["records_path"]) if raw.get("records_path") else None
        id_field = str(raw["id_field"]) if raw.get("id_field") else None
        declared_stdout = sum(key is not None for key in (vector_format, records_path, id_field))
        if declared_stdout not in (0, 3):
            raise BriefError("BRIEF_INVALID", f"{where}: format, records_path and id_field declare together or not at all")
        if records_path is not None and records_path.split(".")[0] != "data":
            raise BriefError("BRIEF_INVALID", f"{where}/records_path: the parsed document sits under 'data'; the path must start at 'data'")
        record = _record(raw["record"], f"{where}/record", declared)
        model["vectors"].append(
            _Vector(
                name=vector_name,
                summary=str(raw.get("summary") or vector_name.replace("_", " ")),
                arguments=arguments,
                inputs=inputs,
                args=tuple(str(token) for token in raw["args"]),
                artifacts=tuple(str(pattern) for pattern in raw.get("artifacts", [])),
                record=record,
                binary=binary,
                report=report,
                format=vector_format,
                records_path=records_path,
                id_field=id_field,
                edges=_edges_of(raw.get("edges"), where, record.cls),
            )
        )
        model["records"].append(record)
    if not model["records"]:
        raise BriefError("BRIEF_INVALID", "the brief declares no record class; every connector serves one")
    # The located read of every upstream and vector (US-CONNECTOR-BUILDER-R020.12):
    # (source id, serving tool, record class, instance environment). An upstream is
    # located by its first GET operation, or its first operation when it has no GET;
    # every CLI vector locates itself, on the command environment.
    located: list[tuple[str, str, str, str]] = []
    specs: dict[str, dict[str, Any]] = {}
    edges_by_source: dict[str, tuple[dict[str, str], ...]] = {}
    instances: dict[str, list[tuple[str, str]]] = {}
    for index, upstream in enumerate(model["upstreams"]):
        for source in _sources_of(brief["upstreams"][index], upstream, f"/upstreams/{index}", declared, n):
            if source.record is not upstream.record:
                model["records"].append(source.record)
            for source_id, instance in source.ids:
                if source.instanced:
                    instances.setdefault(upstream.prefix, []).append((source_id, instance))
                located.append((source_id, source.tool, source.record.cls, instance))
                specs[source_id] = {"id_field": source.id_field, "fields": source.fields, "records_path": source.records_path}
                if source.edges:
                    edges_by_source[source_id] = source.edges
    for vector in model["vectors"]:
        tool = f"{tool_name(n['short_snake'], vector.name)}"
        env = n["_binaries"][vector.binary][0] if vector.binary else n["_command_env"]
        located.append((tool, tool, vector.record.cls, env))
        if vector.format:
            # The vector's declared source (US-CONNECTOR-BUILDER-R047): the SDK locates
            # the records of the parsed document at records_path and reads each record's
            # ID at id_field, both dotted paths as the manifest fields read them.
            specs[tool] = {"id_field": vector.id_field, "fields": {vector.id_field: vector.id_field}, "records_path": vector.records_path}
        if vector.edges:
            edges_by_source[tool] = vector.edges
    model["located"] = located
    model["source_edges"] = edges_by_source
    model["source_specs"] = specs
    model["instances"] = instances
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


def _decoders(csv_used: bool, text_used: bool, header_used: bool = False) -> list[str]:
    """The reply decoders of the media types the brief documents (US-CONNECTOR-BUILDER-R026)."""
    out: list[str] = []
    if text_used:
        out += [
            "def _text(response: Any) -> dict[str, Any]:",
            '    """The plain-text body, as the one `text` field."""',
            '    return {"text": response.text}',
            "",
            "",
        ]
    if csv_used:
        out += [
            "def _cell(value: str, kind: type) -> Any:",
            '    """One CSV cell as its declared type; an empty cell of a typed column is None."""',
            "    if kind is str:",
            "        return value",
            '    if value == "":',
            "        return None",
            "    if kind is bool:",
            '        return value.strip().lower() in ("1", "true", "yes")',
            "    return kind(value)",
            "",
            "",
            *(
                _csv_decoder_with_header()
                if header_used
                else [
                    "def _csv_rows(columns: dict[str, type]) -> Any:",
                    '    """A decoder for a CSV reply: one typed row per record, the header row names the columns."""',
                    "",
                    "    def decode(response: Any) -> dict[str, Any]:",
                    "        try:",
                    "            rows = [",
                    "                {key: _cell(value, columns.get(key, str)) for key, value in row.items()}",
                    "                for row in csv.DictReader(io.StringIO(response.text))",
                    "            ]",
                    "        except ValueError:",
                    *_raise_refusal("            ", "UPSTREAM_UNAVAILABLE", "the reply is not the declared CSV", chained=True),
                    '        return {"rows": rows}',
                    "",
                ]
            ),
            "    return decode",
            "",
            "",
        ]
    return out


def _csv_decoder_with_header() -> list[str]:
    """`_csv_rows` for replies with prose before the header: the header row is located by a skip
    count or a pattern, the rows end at the first line the `stop` pattern matches, and a body
    without the header refuses (US-CONNECTOR-BUILDER-R033)."""
    return [
        "def _csv_rows(",
        "    columns: dict[str, type],",
        "    skip: int = 0,",
        "    match: str | None = None,",
        "    stop: str | None = None,",
        ") -> Any:",
        '    """A decoder for a CSV reply with prose around the table: `skip` or `match` finds the header, `stop` ends the rows."""',
        "",
        "    def decode(response: Any) -> dict[str, Any]:",
        "        lines = response.text.splitlines()",
        "        if match is not None:",
        "            found = next(",
        "                (i for i, line in enumerate(lines) if re.search(match, line)), None",
        "            )",
        "        else:",
        "            found = skip if skip < len(lines) else None",
        "        if found is None:",
        *_raise_refusal("            ", "UPSTREAM_UNAVAILABLE", "the CSV header row was not found"),
        "        kept = [lines[found]]",
        "        for line in lines[found + 1 :]:",
        "            if stop is not None and re.search(stop, line):",
        "                break",
        "            kept.append(line)",
        "        try:",
        "            rows = [",
        "                {key: _cell(value, columns.get(key, str)) for key, value in row.items()}",
        '                for row in csv.DictReader(io.StringIO("\\n".join(kept)))',
        "            ]",
        "        except ValueError:",
        *_raise_refusal("            ", "UPSTREAM_UNAVAILABLE", "the reply is not the declared CSV", chained=True),
        '        return {"rows": rows}',
        "",
    ]


def _guard_helpers(ranged: bool, member: bool, bbox: bool) -> list[str]:
    """The guard functions the brief's declarative guards call, each refusing INVALID_ARGUMENT
    before any request (US-CONNECTOR-BUILDER-R027)."""
    out: list[str] = []
    if ranged:
        out += [
            "",
            "",
            "def _require_range(",
            "    value: Any, name: str, minimum: float | None, maximum: float | None",
            ") -> None:",
            '    """Refuse a number outside its declared range before any request."""',
            "    if value is None:",
            "        return",
            "    if minimum is not None and value < minimum:",
            "        raise RefusalError(",
            '            "INVALID_ARGUMENT", f"the argument {name} is below its minimum {minimum}"',
            "        )",
            "    if maximum is not None and value > maximum:",
            "        raise RefusalError(",
            '            "INVALID_ARGUMENT", f"the argument {name} is above its maximum {maximum}"',
            "        )",
        ]
    if member:
        out += [
            "",
            "",
            "def _require_member(value: Any, name: str, allowed: tuple[Any, ...]) -> None:",
            '    """Refuse a value outside its declared set before any request."""',
            "    if value is not None and value not in allowed:",
            "        raise RefusalError(",
            '            "INVALID_ARGUMENT", f"the argument {name} must be one of {allowed}"',
            "        )",
        ]
    if bbox:
        out += [
            "",
            "",
            "def _require_bbox_area(value: Any, name: str, limit: float) -> None:",
            '    """Refuse a `west,south,east,north` box larger than its declared area, in square degrees."""',
            "    if value is None:",
            "        return",
            "    try:",
            '        west, south, east, north = (float(part) for part in str(value).split(","))',
            "    except ValueError:",
            "        raise RefusalError(",
            '            "INVALID_ARGUMENT", f"the argument {name} is not west,south,east,north"',
            "        ) from None",
            "    if (east - west) * (north - south) > limit:",
            "        raise RefusalError(",
            '            "INVALID_ARGUMENT", f"the argument {name} exceeds {limit} square degrees"',
            "        )",
        ]
    return out


def _rest_api_client(n: dict[str, str], upstreams: list[_Upstream]) -> str:
    """One client class per upstream: one method per operation, the docstring verb sets the risk
    class. Every request goes through `_send`, which maps the transport failures and the error
    replies to the typed refusals the contracts declare (US-CONNECTOR-BUILDER-R020.11)."""
    guarded = any(param.place == "path" for upstream in upstreams for operation in upstream.operations for param in operation.params)
    destructive = any(operation.risk == "destructive" for upstream in upstreams for operation in upstream.operations)
    operations = [operation for upstream in upstreams for operation in upstream.operations]
    csv_used = any(operation.media == "csv" for operation in operations)
    text_used = any(operation.media == "text" for operation in operations)
    decoded = csv_used or text_used
    header_used = any(operation.header for operation in operations)
    guards = {key for operation in operations for guard in operation.guards for key in ("enum", "bbox_max_area") if key in guard}
    ranged = any("enum" not in guard and "bbox_max_area" not in guard for operation in operations for guard in operation.guards)
    parts = [
        f'"""The {n["Display"]} API operations, generated from the connector brief.',
        "",
        "The SDK serves one MCP tool per public method, one prefix per upstream. The HTTP",
        "verb in each docstring sets the tool's risk class: GET is read-only, PUT and POST",
        "write, DELETE is destructive and asks the caller to confirm.",
        '"""',
        "",
        *[f"import {module}" for module in ("csv", "io", "re") if csv_used and (module != "re" or header_used)],
        "from typing import Any",
        "",
        "import httpx",
        "from scion_sdk.exceptions import RefusalError",
    ]
    if destructive:
        parts.append("from scion_sdk.mcp.destructive import destructive_operation")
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
        "",
        "",
        *_decoders(csv_used, text_used, header_used),
        "def _send(call: Any, *args: Any, decode: Any = None, **kwargs: Any) -> dict[str, Any]:"
        if decoded
        else "def _send(call: Any, *args: Any, **kwargs: Any) -> dict[str, Any]:",
        '    """One request: transport failures and error replies become the typed refusals."""',
        "    try:",
        "        response = call(*args, **kwargs)",
        "    except httpx.TimeoutException:",
    ]
    parts += _raise_refusal("        ", "TIMEOUT", _REST_REFUSAL_WHEN["TIMEOUT"], chained=True)
    parts += ["    except httpx.RequestError:"]
    parts += _raise_refusal("        ", "UPSTREAM_UNAVAILABLE", _REST_REFUSAL_WHEN["UPSTREAM_UNAVAILABLE"], chained=True)
    parts += ["    if response.status_code == 429:"]
    parts += _raise_refusal("        ", "RATE_LIMITED", _REST_REFUSAL_WHEN["RATE_LIMITED"])
    parts += ["    if response.status_code in (401, 403):"]
    parts += _raise_refusal("        ", "AUTH_FAILED", _REST_REFUSAL_WHEN["AUTH_FAILED"])
    parts += ["    if response.status_code == 404:"]
    parts += _raise_refusal("        ", "NOT_FOUND", _REST_REFUSAL_WHEN["NOT_FOUND"])
    parts += ["    if response.status_code in (400, 422):"]
    parts += _raise_refusal("        ", "INVALID_ARGUMENT", _REST_REFUSAL_WHEN["INVALID_ARGUMENT"])
    parts += ["    return (decode or _result)(response)" if decoded else "    return _result(response)"]
    parts += _guard_helpers(ranged, "enum" in guards, "bbox_max_area" in guards)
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
            for line in _method(operation, send=True).splitlines():
                parts.append(line)
    return "\n".join(parts) + "\n"


def _report_helpers(kinds: set[str]) -> list[str]:
    """The decoders of the structured reports the brief's vectors declare: one verdict per case,
    read from the report file the runner wrote, never from its output text (R029)."""
    out: list[str] = []
    if "junit" in kinds:
        out += [
            "def _junit_case(case: Any) -> dict[str, str]:",
            '    """One JUnit test case as its verdict: pass unless it holds a failure, an error or a skip."""',
            '    verdict = "pass"',
            '    for tag, held in (("failure", "fail"), ("error", "error"), ("skipped", "skipped")):',
            "        if case.find(tag) is not None:",
            "            verdict = held",
            "            break",
            '    name = f"{case.get(\'classname\', \'\')}.{case.get(\'name\', \'\')}".strip(".")',
            '    return {"name": name, "verdict": verdict}',
            "",
            "",
        ]
    if "json" in kinds:
        out += [
            "_VERDICTS = {",
            '    "pass": "pass",',
            '    "passed": "pass",',
            '    "ok": "pass",',
            '    "fail": "fail",',
            '    "failed": "fail",',
            '    "failure": "fail",',
            '    "error": "error",',
            '    "skip": "skipped",',
            '    "skipped": "skipped",',
            "}",
            "",
            "",
        ]
    out += [
        "def _cases(root: Path, report: tuple[str, ...] | None) -> list[dict[str, str]]:",
        '    """One verdict per test case, read from the structured report the runner wrote."""',
        "    if report is None:",
        "        return []",
        "    path = root / report[1]",
        "    try:",
    ]
    if "junit" in kinds:
        out += [
            '        if report[0] == "junit":',
            "            return [",
            "                _junit_case(case)",
            '                for case in ElementTree.parse(path).getroot().iter("testcase")',
            "            ]",
        ]
    if "json" in kinds:
        out += [
            '        found = json.loads(path.read_text(encoding="utf-8"))',
            '        for step in filter(None, report[2].split(".")):',
            "            found = found[step]",
            "        return [",
            "            {",
            '                "name": str(item[report[3]]),',
            '                "verdict": _VERDICTS.get(str(item[report[4]]).lower(), "error"),',
            "            }",
            "            for item in found",
            "        ]",
        ]
    else:
        out += ['        raise ValueError("no report format")']
    catch = "(OSError, ValueError, KeyError, TypeError, ElementTree.ParseError)" if "junit" in kinds else "(OSError, ValueError, KeyError, TypeError)"
    out += [f"    except {catch}:"]
    out += _raise_refusal("        ", "REPORT_INVALID", _CLI_REFUSAL_WHEN["REPORT_INVALID"], chained=True)
    out += ["", ""]
    return out


def _cli_api_client(n: dict[str, str], vectors: list[_Vector], class_name: str = "Api") -> str:
    """One method per vector: the vector is built from the arguments, the run is bounded and sandboxed.

    With `binaries:` the run names the binary its vector uses (R029); a vector with a `report:`
    returns one verdict per case read from that structured report."""
    binaries = n["_binaries"]
    reports = {vector.report[0] for vector in vectors if vector.report}
    json_vectors = [vector for vector in vectors if vector.format]
    parts = [
        f'"""The {n["Display"]} CLI vectors, generated from the connector brief.',
        "",
        "The SDK serves one MCP tool per public method. Every run is bounded by a timeout",
        "setting, runs in a sandbox the run creates and cleans, and collects the declared",
        "artifact patterns from the sandbox into the result.",
        '"""',
        "",
        *(["import json"] if "json" in reports or json_vectors else []),
        "import shutil",
        "import subprocess",
        "import tempfile",
        "from pathlib import Path",
        "from typing import Any",
        "",
        *(["from defusedxml import ElementTree"] if "junit" in reports else []),
        "from scion_sdk.config import setting",
        "from scion_sdk.exceptions import RefusalError",
        "",
        "",
    ]
    if any(vector.arguments for vector in vectors):
        parts += [
            "def _require_argument(value: str, name: str) -> None:",
            '    """Refuse an empty argument with the code the contracts declare, before any run."""',
            '    if value == "":',
            '        raise RefusalError("INVALID_ARGUMENT", f"the argument {name!r} is empty")',
            "",
            "",
        ]
    if reports:
        parts += _report_helpers(reports)
    if binaries:
        parts += [
            "def _command(binary: str) -> str:",
            '    """The executable of one named binary, from its setting with the brief\'s default."""',
            "    names = {",
            *[f'        {json.dumps(key)}: setting("{env}", {json.dumps(default)}),' for key, (env, default) in binaries.items()],
            "    }",
            "    name = names[binary]",
        ]
    else:
        parts += [
            "def _command() -> str:",
            '    """The executable name, from the setting with the brief\'s default."""',
            f'    name = setting("{n["_command_env"]}", {json.dumps(n["_cli"])})',
        ]
    parts += [
        "    if shutil.which(name) is None:",
        '        raise RefusalError("CLI_NOT_FOUND", f"the executable {name!r} is not on PATH")',
        "    return name",
        "",
        "",
        "def _run(",
        *(
            [
                *(["    binary: str,"] if binaries else []),
                "    vector: list[str],",
                "    inputs: dict[str, str],",
                "    artifacts: tuple[str, ...],",
                *(["    report: tuple[str, ...] | None = None,"] if reports else []),
                *(["    parse: bool = False,"] if json_vectors else []),
            ]
            if binaries or reports or json_vectors
            else ["    vector: list[str], inputs: dict[str, str], artifacts: tuple[str, ...]"]
        ),
        ") -> dict[str, Any]:",
        '    """One bounded run in the sandbox the run creates; the artifacts come back by name."""',
        f'    bound = setting("{n["_timeout_env"]}", {n["_timeout"]})',
        f'    with tempfile.TemporaryDirectory(prefix="{n["short_snake"]}-") as sandbox:',
        "        root = Path(sandbox)",
        "        for file, text in inputs.items():",
        '            (root / file).write_text(text, encoding="utf-8")',
        "        try:",
        "            done = subprocess.run(",
        f"                [_command({'binary' if binaries else ''}), *vector],",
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
    ]
    if reports or json_vectors:
        parts += [
            "        result = {",
            '            "exit_code": done.returncode,',
            '            "stdout": done.stdout,',
            '            "artifacts": found,',
            "        }",
        ]
        if reports:
            parts += ["        if report is not None:", '            result["cases"] = _cases(root, report)']
        if json_vectors:
            parts += [
                "        if parse:",
                "            try:",
                '                result["data"] = json.loads(done.stdout)',
                "            except ValueError:",
            ]
            parts += _raise_refusal("                ", "OUTPUT_INVALID", _CLI_REFUSAL_WHEN["OUTPUT_INVALID"], chained=True)
        parts += ["        return result"]
    else:
        parts += ['        return {"exit_code": done.returncode, "stdout": done.stdout, "artifacts": found}']
    parts += [
        "",
        "",
        f"class {class_name}:",
        f'    """One method per {n["Display"]} CLI vector."""',
    ]
    for vector in vectors:
        parts += ["", _def_line(vector.name, ["self"] + [f"{argument}: str" for argument in vector.arguments], "-> dict[str, Any]:")]
        parts.append(f'        """{_clean(vector.summary)}."""')
        for argument in vector.arguments:
            parts += _argument_call("        ", argument)
        items = [_vector_item(token, vector.arguments) for token in vector.args]
        parts.append("        return _run(")
        if binaries:
            parts.append(f"            {json.dumps(vector.binary)},")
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
        if vector.report:
            parts += _collection("            ", "report=(", [json.dumps(value) for value in vector.report], "),")
        if vector.format:
            parts.append("            parse=True,")
        parts.append("        )")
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
    # ruff-format keeps double quotes unless they would need more escapes than single ones.
    if '"' in script and script.count("'") < script.count('"'):
        return "'" + script.replace("'", "\\'") + "'"
    return json.dumps(script)


def _setenvs(indent: str, n: dict[str, Any], script: str) -> str:
    """The fake executable on every command setting of the brief: the one command, or each named binary."""
    envs = [env for env, _default in n["_binaries"].values()] or [n["_command_env"]]
    return "\n".join(_setenv(indent, env, script) for env in envs)


def _setenv(indent: str, name: str, script: str) -> str:
    """A `monkeypatch.setenv` call in one of the shapes ruff-format keeps, at any width."""
    literal = _script_literal(script)
    fake = f"_fake(tmp_path, {literal})"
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


def _from_import(module: str, names: Iterable[str]) -> list[str]:
    """`from <module> import <names>`, one name per line inside parentheses when ruff wraps it.

    The generated repository ships no `[tool.ruff]` section, so its own ruff reads
    the default column limit: a from-import longer than that limit must already be
    the parenthesized form, or `ruff check` reports I001 and `ruff format` rewrites
    the file the scaffold just wrote (US-CONNECTOR-BUILDER-R020.10, the hook-clean
    claim of R020.8 at an upstream count the two-upstream fixtures never reach).
    """
    ordered = sorted(names)
    one = f"from {module} import " + ", ".join(ordered)
    if len(one) <= LINE_LIMIT:
        return [one]
    return [f"from {module} import ("] + [f"    {name}," for name in ordered] + [")"]


def _rest_auth(n: dict[str, str], upstreams: list[_Upstream], cli_class: str | None = None) -> str:
    """One `client_factory` declaration per upstream and one getter per client class."""
    names = ["Bearer"] if any(upstream.auth == "bearer" for upstream in upstreams) else []
    names += ["ApiKey"] if any(upstream.auth == "api_key" for upstream in upstreams) else []
    names += ["NoAuth"] if any(upstream.auth == "none" for upstream in upstreams) else []
    names += ["client_factory"]
    parts = [
        f'"""The place each {n["Display"]} upstream client is declared, from SDK components."""',
        "",
        *_from_import("scion_sdk.auth.declare", names),
        "",
        *_from_import(".api_client", (upstream.client for upstream in upstreams)),
        *(_from_import(".cli_client", [cli_class]) if cli_class else []),
        "",
        "# Auth scheme, TLS profile, delegation, retries and credential rotation are SDK",
        "# components. Swap a scheme — `Bearer`, `NoAuth`, `ApiKey`, `Basic`,",
        "# `ClientCredentials`, `RefreshToken` or `SessionLogin` — to match the API.",
    ]
    for upstream in upstreams:
        if upstream.auth == "bearer":
            auth = f'Bearer(env="{upstream.token_env}")'
        elif upstream.auth == "api_key":
            auth = f'ApiKey(env="{upstream.token_env}", query="{upstream.key_param}")'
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
        parts += [
            "",
            "",
            f"def {upstream.getter}() -> {upstream.client}:",
            f'    """Return the {upstream.prefix} client over the SDK-governed HTTP client."""',
            f"    return {upstream.client}(_{upstream.prefix}_http())",
        ]
    if cli_class:
        parts += [
            "",
            "",
            f"def get_cli_client() -> {cli_class}:",
            '    """Return the CLI client; the commands and the bound are settings read per call."""',
            f"    return {cli_class}()",
        ]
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


def _init(n: dict[str, str], clients: list[str], getters: list[str], prefixes: list[str], cli_class: str | None = None) -> str:
    """The connector declaration: one prefix per upstream through the SDK `verbose_targets`;
    in a mixed connector the last client is the CLI one, imported from its own module."""
    rest_clients = [client for client in clients if client != cli_class]
    parts = [
        f'"""MCP connector for {n["Display"]}."""',
        "",
        "from scion_sdk.connector import Connector",
        "",
        *_from_import(".api_client", rest_clients),
        *_from_import(".auth", getters),
        *(_from_import(".cli_client", [cli_class]) if cli_class else []),
        "",
        "connector = Connector(",
        f"    api={clients[0]},",
        f"    get_client={getters[0]},",
        f'    tool_prefix="{prefixes[0]}",',
    ]
    if len(clients) > 1:
        parts.append("    verbose_targets=(")
        for client, getter, prefix in zip(clients[1:], getters[1:], prefixes[1:], strict=True):
            one = f'        {{"client_cls": {client}, "get_client": {getter}, "prefix": "{prefix}"}}' + ","
            if len(one) <= 88:
                parts.append(one)
            else:
                parts += [
                    "        {",
                    f'            "client_cls": {client},',
                    f'            "get_client": {getter},',
                    f'            "prefix": "{prefix}",',
                    "        },",
                ]
        parts.append("    ),")
    parts += [
        f'    instructions="Operate {n["Display"]}. Read before you change; confirm before you delete.",',
        ")",
        "",
    ]
    return "\n".join(parts)


def _fields_literal(fields: dict[str, str]) -> str:
    """The `fields` mapping in the shape ruff-format keeps at its eight-space indent."""
    one = "{" + ", ".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in fields.items()) + "}"
    if len(one) + len("        fields=,") <= LINE_LIMIT:
        return one
    return "{\n" + "".join(f"            {json.dumps(k)}: {json.dumps(v)},\n" for k, v in fields.items()) + "        }"


def _edges_literal(edges: tuple[dict[str, str], ...]) -> str:
    """The `edges=[...]` argument of one declared source, in the shape ruff-format keeps."""
    if not edges:
        return ""
    body = "".join(
        "            {\n" + "".join(f"                {json.dumps(k)}: {json.dumps(v)},\n" for k, v in edge.items()) + "            },\n"
        for edge in edges
    )
    return "        edges=[\n" + body + "        ],\n"


def _sources(n: dict[str, str], model: dict[str, Any]) -> str:
    """One declared source per located read (US-CONNECTOR-BUILDER-R020.12): the record class,
    `id_field=id` and the tool that serves it — every upstream and every CLI vector."""
    entries = []
    for source_id, tool, cls, _instance in model["located"]:
        spec = model["source_specs"].get(source_id)
        id_field = spec["id_field"] if spec else "id"
        fields = spec["fields"] if spec else {"id": "id"}
        options = f'        records_path={json.dumps(spec["records_path"])},\n' if spec and spec["records_path"] else ""
        entries.append(
            "    source_meta(\n"
            f'        tool="{tool}",\n'
            f'        source_id="{source_id}",\n'
            f'        record_type="{cls}",\n'
            f"        id_field={json.dumps(fields[id_field])},\n"
            f'        ontology_class="{cls}",\n'
            f"        fields={_fields_literal(fields)},\n" + options + _edges_literal(model["source_edges"].get(source_id, ())) + "    ),"
        )
    return (
        '"""Declared data sources: typed data the SDK reads with `load_declaration`."""\n\n'
        "from scion_sdk.ingest.live_declaration import source_meta\n\n"
        "SCHEMA_VERSION = 1\n\n"
        "SOURCES = (\n" + "\n".join(entries) + "\n)\n"
    )


def _rest_refusals(upstream: _Upstream, operation: Operation) -> list[tuple[str, str]]:
    """The refusals one operation's contract step declares, derived from the brief: the auth
    failure of an authenticated upstream, the parameter codes of the arguments the operation
    takes, and the transport codes on every step (US-CONNECTOR-BUILDER-R020.11)."""
    pairs: list[tuple[str, str]] = []
    if upstream.auth != "none":
        pairs.append(("AUTH_FAILED", _REST_REFUSAL_WHEN["AUTH_FAILED"]))
    if any(param.place == "path" for param in operation.params):
        pairs.append(("NOT_FOUND", _REST_REFUSAL_WHEN["NOT_FOUND"]))
    if operation.params:
        pairs.append(("INVALID_ARGUMENT", _REST_REFUSAL_WHEN["INVALID_ARGUMENT"]))
    pairs += [
        ("UPSTREAM_UNAVAILABLE", _REST_REFUSAL_WHEN["UPSTREAM_UNAVAILABLE"]),
        ("RATE_LIMITED", _REST_REFUSAL_WHEN["RATE_LIMITED"]),
        ("TIMEOUT", _REST_REFUSAL_WHEN["TIMEOUT"]),
    ]
    return pairs


def _vector_refusals(vector: _Vector) -> list[tuple[str, str]]:
    """The refusals one CLI vector's contract step declares: the argument guard when the vector
    takes arguments, the executable and the run bound on every vector, the unreadable report of
    a vector that declares one and the no-JSON stdout of one that parses its stdout
    (US-CONNECTOR-BUILDER-R020.11, US-CONNECTOR-BUILDER-R047)."""
    pairs: list[tuple[str, str]] = []
    if vector.arguments:
        pairs.append(("INVALID_ARGUMENT", _CLI_REFUSAL_WHEN["INVALID_ARGUMENT"]))
    pairs += [
        ("CLI_NOT_FOUND", _CLI_REFUSAL_WHEN["CLI_NOT_FOUND"]),
        ("TIMEOUT", _CLI_REFUSAL_WHEN["TIMEOUT"]),
    ]
    if vector.report:
        pairs.append(("REPORT_INVALID", _CLI_REFUSAL_WHEN["REPORT_INVALID"]))
    if vector.format:
        pairs.append(("OUTPUT_INVALID", _CLI_REFUSAL_WHEN["OUTPUT_INVALID"]))
    return pairs


def _star_tuple(name: str, groups: list[str]) -> list[str]:
    """`NAME = (*GROUP, *GROUP)` — the served tuple assembled from imported names,
    inline while it fits and one group per line when ruff would wrap it."""
    one = f"{name} = (" + ", ".join(f"*{group}" for group in groups) + ")"
    if len(one) <= LINE_LIMIT:
        return [one]
    return [f"{name} = ("] + [f"    *{group}," for group in groups] + [")"]


def _locations_text(model: dict[str, Any]) -> str:
    """`contracts/_locations.py`: one `DataLocation` per located read, holding the
    record class, naming the instance and the tool that reads it."""
    lines = [
        '"""The data locations of the surface: one per declared source."""',
        "",
        *_from_import("scion_sdk.surface_contracts", ["DataLocation"]),
        "",
        "LOCATIONS = (",
    ]
    for source_id, tool, cls, instance in model["located"]:
        lines += [
            "    DataLocation(",
            f'        "{source_id}",',
            f'        ("{cls}",),',
            f'        "{instance}",',
            f'        "{tool}",',
            '        federation_key="id",',
            "    ),",
        ]
    lines.append(")")
    return "\n".join(lines) + "\n"


def _contracts(n: dict[str, str], model: dict[str, Any]) -> dict[str, str]:
    """The contracts package (US-CONNECTOR-BUILDER-R020.7): the declaration entry
    `connector_contracts.py` re-exports the four served tuples; `contracts/__init__.py`
    assembles them from one module per resource — a REST `{prefix}_{resource}` or a CLI
    vector — and the locations module. Every declaration stays statically reachable from
    the entry, built from builder calls, literals and imported names: the aggregator
    pattern the fleet's single-file reader reads."""
    pkg = n["pkg"]
    cli = not model["upstreams"]
    modules: list[str] = []
    contracts_text: dict[str, str] = {}
    links_text: dict[str, str] = {}
    tasks: list[str] = []
    for upstream in model["upstreams"]:
        groups: dict[str, list[Operation]] = {}
        for operation in upstream.operations:
            groups.setdefault(operation.resource, []).append(operation)
        for resource, group in groups.items():
            task = f"{upstream.prefix}-{resource.replace('_', '-')}"
            module = f"{upstream.prefix}_{resource}"
            tasks.append(task)
            steps = []
            for operation in group:
                params = [param.name for param in operation.params if param.required]
                step = ["            ToolStep(", f'                "{tool_name(upstream.prefix, operation.name)}",']
                step += _field("                ", "params", [json.dumps(param) for param in params])
                step.append('                result=("id",),')
                step += _field(
                    "                ",
                    "refusals",
                    [f'Refusal("{code}", "{when}")' for code, when in _rest_refusals(upstream, operation)],
                )
                steps += step + ["            ),"]
            contracts_text[module] = f'    ToolUseContract(\n        "{task}",\n        (\n' + "\n".join(steps) + "\n        ),\n    ),"
            link = ["    SurfaceLink(", f'        "{task}",']
            link += _field("        ", "tools", [json.dumps(f"{tool_name(upstream.prefix, operation.name)}") for operation in group])
            link += [
                f'        prompts=("{n["short"]}-operator", "{n["short"]}-steward"),',
                f'        skills=("{n["short"]}-operations",),',
                "    ),",
            ]
            links_text[module] = "\n".join(link)
            modules.append(module)
    for vector in model["vectors"]:
        task = f"{n['short_snake']}-{vector.name.replace('_', '-')}"
        module = vector.name
        tasks.append(task)
        step = ["            ToolStep(", f'                "{tool_name(n["short_snake"], vector.name)}",']
        step += _field("                ", "params", [json.dumps(argument) for argument in vector.arguments])
        result_keys = ["exit_code", "stdout", "artifacts"]
        if vector.report:
            result_keys.append("cases")
        if vector.format:
            result_keys.append("data")
        step.append("                result=(" + ", ".join(json.dumps(key) for key in result_keys) + "),")
        step += _field(
            "                ",
            "refusals",
            [f'Refusal("{code}", "{when}")' for code, when in _vector_refusals(vector)],
        )
        step.append("            ),")
        contracts_text[module] = f'    ToolUseContract(\n        "{task}",\n        (\n' + "\n".join(step) + "\n        ),\n    ),"
        link = ["    SurfaceLink(", f'        "{task}",']
        link += _field("        ", "tools", [json.dumps(f"{tool_name(n['short_snake'], vector.name)}")])
        link += [
            f'        prompts=("{n["short"]}-operator", "{n["short"]}-steward"),',
            f'        skills=("{n["short"]}-operations",),',
            "    ),",
        ]
        links_text[module] = "\n".join(link)
        modules.append(module)
    files: dict[str, str] = {}
    for module in modules:
        upper = module.upper()
        files[f"{pkg}/contracts/{module}.py"] = (
            '"""One resource of the brief: its contract and its link."""\n\n'
            + "\n".join(_from_import("scion_sdk.surface_contracts", ["Refusal", "SurfaceLink", "ToolStep", "ToolUseContract"]))
            + "\n\n"
            + f"{upper}_CONTRACTS = (\n{contracts_text[module]}\n)\n"
            + f"{upper}_LINKS = (\n{links_text[module]}\n)\n"
        )
    files[f"{pkg}/contracts/_locations.py"] = _locations_text(model)
    # The aggregator: every import first (the generated repository's ruff reads E402
    # and I001), sorted the way ruff's isort sorts them — `._locations` first, then
    # the resource modules by name. The star tuples keep the brief's order: a starred
    # imported name is statically traceable. LOCATIONS is only re-exported, so it
    # takes the explicit re-export form ruff accepts.
    aggregator = [
        '"""The contracts package: the served tuples, assembled one resource at a time."""',
        "",
        "from scion_sdk.surface_contracts import BusinessRole",
        "",
        "from ._locations import LOCATIONS as LOCATIONS",
    ]
    for module in sorted(modules):
        upper = module.upper()
        aggregator += _from_import(f".{module}", [f"{upper}_CONTRACTS", f"{upper}_LINKS"])
    aggregator.append("")
    aggregator += _star_tuple("CONTRACTS", [f"{module.upper()}_CONTRACTS" for module in modules])
    aggregator += _star_tuple("LINKS", [f"{module.upper()}_LINKS" for module in modules])
    roles = ["ROLES = (", "    BusinessRole(", '        "steward",']
    roles += _field("        ", "tasks", [json.dumps(task) for task in tasks])
    roles += ["    ),", ")"]
    aggregator += roles
    files[f"{pkg}/contracts/__init__.py"] = "\n".join(aggregator) + "\n"
    files[f"{pkg}/connector_contracts.py"] = (
        f'"""What the {n["Display"]} surface declares: tool use, links, data locations and roles.\n\n'
        'The SDK serves these as the `ontology://` contracts resource and answers "how\n'
        'do I do task X" from them. Every tool is called by a step and named by a link.\n'
        "The declarations live one module per resource in the `contracts` package;\n"
        "this module re-exports the four served tuples.\n"
        '"""\n\n'
        "from .contracts import CONTRACTS, LINKS, LOCATIONS, ROLES\n"
        "\n"
        '__all__ = ("CONTRACTS", "LINKS", "LOCATIONS", "ROLES")\n'
    )
    return files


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
    emitted: set[str] = set()
    for record in model["records"]:
        # The ontology holds one class per record class: two upstreams that share
        # a record class (one host split in two, say) declare it once.
        if record.cls in emitted:
            continue
        emitted.add(record.cls)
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


_py_literal = py_literal


def _guard_for(operation: Operation, name: str) -> dict[str, Any] | None:
    return next((guard for guard in operation.guards if guard["arg"] == name), None)


def _valid_value(guard: dict[str, Any], kind: str) -> Any:
    """A value the guard accepts."""
    if "enum" in guard:
        return guard["enum"][0]
    if "bbox_max_area" in guard:
        return f"0,0,{float(guard['bbox_max_area']) ** 0.5 / 2:g},{float(guard['bbox_max_area']) ** 0.5 / 2:g}"
    value = guard["min"] if "min" in guard else guard["max"]
    return int(value) if kind == "int" else float(value)


def _invalid_value(guard: dict[str, Any], kind: str) -> Any:
    """A value the guard refuses."""
    if "enum" in guard:
        return "not-a-member"
    if "bbox_max_area" in guard:
        return f"0,0,{float(guard['bbox_max_area']) + 1:g},1"
    value = guard["max"] + 1 if "max" in guard else guard["min"] - 1
    return int(value) if kind == "int" else float(value)


def _sample(operation: Operation) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any] | None]:
    """The sample call of one operation: (arguments, expected query, expected body)."""
    args: dict[str, Any] = {}
    query: dict[str, Any] = {}
    body: dict[str, Any] = {}
    has_body = False
    for param in operation.params:
        value = "1" if param.place == "path" else _SAMPLES.get(param.type, "x")
        guard = _guard_for(operation, param.name)
        if guard is not None:
            value = _valid_value(guard, param.type)
        args[param.name] = value
        if param.place == "query":
            query[param.wire] = _query_value(value)
        elif param.place == "body":
            body[param.wire] = value
            has_body = True
    for wire, value in operation.fixed:
        if operation.method in ("GET", "HEAD"):
            query[wire] = _query_value(value)
        else:
            body[wire] = value
            has_body = True
    return args, query, (body if has_body else None)


def _row_element(value: Any, indent: str) -> str:
    """One row element at `indent`: its literal inline while the line fits, else exploded.

    Ruff-format explodes a collection that does not fit its column limit and keeps
    the exploded shape because of the trailing comma, so the scaffold writes that
    shape itself instead of handing the formatter a file to re-write.
    """
    one = _py_literal(value)
    if len(indent) + len(one) + 1 <= 88:
        return one
    if isinstance(value, dict) and value:
        items = [f"{json.dumps(key)}: {_row_element(item, indent + '    ')}" for key, item in value.items()]
        return "{\n" + "".join(f"{indent}    {item},\n" for item in items) + f"{indent}}}"
    if isinstance(value, list) and value:
        items = [_row_element(item, indent + "    ") for item in value]
        return "[\n" + "".join(f"{indent}    {item},\n" for item in items) + f"{indent}]"
    return one


def _row(indent: str, elements: list[str]) -> str:
    """One data row: inline when it fits, else one element per line with a trailing comma."""
    inline = f"{indent}(" + ", ".join(elements) + "),"
    if len(inline) <= 88 and not any("\n" in element for element in elements):
        return inline
    return f"{indent}(\n" + "".join(f"{indent}    {element},\n" for element in elements) + f"{indent}),"


def _rest_tests(n: dict[str, str], upstreams: list[_Upstream]) -> str:
    """The generated REST tests: `httpx.MockTransport` with real assertions, no socket opened."""
    sid = n["spec_id"]
    clients = sorted({upstream.client for upstream in upstreams})
    guarded = any(param.place == "path" for upstream in upstreams for operation in upstream.operations for param in operation.params)
    rows: list[str] = []
    guard_rows: list[str] = []
    guard_inline: list[str] = []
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
                        _row_element(args, "        "),
                        _row_element(query, "        "),
                        _row_element(body, "        ") if body is not None else "None",
                    ],
                )
            )
            if any(param.place == "path" for param in operation.params):
                empty = {
                    param.name: "" if param.place == "path" else _SAMPLES.get(param.type, "x")
                    for param in operation.params
                }
                elements = [upstream.client, json.dumps(operation.name), _row_element(empty, "        ")]
                guard_rows.append(_row("    ", elements))
                guard_inline.append("(" + ", ".join(elements) + ")")
    breaches: list[str] = []
    for upstream in upstreams:
        for operation in upstream.operations:
            args, _query, _body = _sample(operation)
            for guard in operation.guards:
                kinds = {param.name: param.type for param in operation.params}
                bad = {**args, str(guard["arg"]): _invalid_value(guard, kinds[str(guard["arg"])])}
                breaches.append(_row("    ", [upstream.client, json.dumps(operation.name), _row_element(bad, "        ")]))
    text = (
        f'"""Tests of the {n["Display"]} client logic. SDK behavior is tested by the SDK plugin."""\n\n'
        "import json\n\n"
        "import httpx\n"
        "import pytest\n"
        "from scion_sdk.exceptions import RefusalError\n"
    )
    # The generated package is first-party to the repository's own ruff, so it reads
    # in a block of its own after the third-party block: the blank line is required.
    text += "\n" + "\n".join(_from_import(f"{n['pkg']}.api_client", clients)) + "\n"
    text += f"from {n['pkg']}.connector_contracts import CONTRACTS\n"
    text += (
        f'\nBASE = "{_TEST_BASE}"\n\n\n'
        "def _client(handler):\n"
        '    """A client over the mock transport: no test opens a socket."""\n'
        "    return httpx.Client(base_url=BASE, transport=httpx.MockTransport(handler))\n\n\n"
        "# (client class, method, HTTP verb, path as sent, arguments, query, body)\n"
        "OPERATIONS = (\n" + "\n".join(rows) + "\n)\n\n"
        "# (status, refusal code) an error reply maps to\n"
        "MAPPED = (\n"
        '    (429, "RATE_LIMITED"),\n'
        '    (401, "AUTH_FAILED"),\n'
        '    (403, "AUTH_FAILED"),\n'
        '    (404, "NOT_FOUND"),\n'
        '    (400, "INVALID_ARGUMENT"),\n'
        '    (422, "INVALID_ARGUMENT"),\n'
        ")\n\n"
        "# (failure, refusal code) a transport failure maps to\n"
        "TRANSPORT = (\n"
        '    (httpx.TimeoutException, "TIMEOUT"),\n'
        '    (httpx.ConnectError, "UPSTREAM_UNAVAILABLE"),\n'
        ")\n\n\n"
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
        "\n\n"
        f"# spec: {sid}-R002\n"
        f'@pytest.mark.spec("{sid}-R002")\n'
        '@pytest.mark.parametrize("status,code", MAPPED)\n'
        "def test_an_error_reply_refuses_with_its_typed_code(status, code):\n"
        "    _, name, _, _, args, _, _ = OPERATIONS[0]\n\n"
        "    def handler(request):\n"
        '        return httpx.Response(status, json={"error": "the provider refused the call"})\n\n'
        f"    client = {upstreams[0].client}(_client(handler))\n"
        "    with pytest.raises(RefusalError) as error:\n"
        "        getattr(client, name)(**args)\n"
        "    assert error.value.reason == code\n"
        "\n\n"
        f"# spec: {sid}-R002\n"
        f'@pytest.mark.spec("{sid}-R002")\n'
        '@pytest.mark.parametrize("failure,code", TRANSPORT)\n'
        "def test_a_transport_failure_refuses_with_its_typed_code(failure, code):\n"
        "    _, name, _, _, args, _, _ = OPERATIONS[0]\n\n"
        "    def handler(request):\n"
        '        raise failure("the provider never answered")\n\n'
        f"    client = {upstreams[0].client}(_client(handler))\n"
        "    with pytest.raises(RefusalError) as error:\n"
        "        getattr(client, name)(**args)\n"
        "    assert error.value.reason == code\n"
        "\n\n"
        f"# spec: {sid}-R002\n"
        f'@pytest.mark.spec("{sid}-R002")\n'
        "def test_every_contract_step_declares_its_refusals():\n"
        "    for contract in CONTRACTS:\n"
        "        for step in contract.steps:\n"
        '            assert step.refusals, f"{contract.task}: {step.tool} declares no refusal"\n'
    )
    if breaches:
        text += (
            "\n\n# (client class, method, arguments with one guarded argument out of bounds)\n"
            "BREACHES = (\n" + "\n".join(breaches) + "\n)\n\n\n"
            f"# spec: {sid}-R002\n"
            f'@pytest.mark.spec("{sid}-R002")\n'
            '@pytest.mark.parametrize("case", BREACHES)\n'
            "def test_a_guarded_argument_out_of_bounds_refuses_before_any_request(case):\n"
            "    client, name, args = case\n"
            "    calls = []\n\n"
            "    def handler(request):\n"
            "        calls.append(request)\n"
            '        return httpx.Response(200, json={"id": "1"})\n\n'
            "    with pytest.raises(RefusalError) as error:\n"
            "        getattr(client(_client(handler)), name)(**args)\n"
            '    assert error.value.reason == "INVALID_ARGUMENT"\n'
            "    assert calls == []\n"
        )
    if guarded:
        joined = "GUARDED = (" + ", ".join(guard_inline) + ",)"
        table = joined if len(joined) <= 88 else "GUARDED = (\n" + "\n".join(guard_rows) + "\n)"
        text += (
            "\n\n# (client class, method, arguments with the path argument empty)\n"
            + table
            + "\n\n\n"
            + f"# spec: {sid}-R002\n"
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


def _artifact_files(patterns: tuple[str, ...]) -> list[str]:
    """One sandbox file per declared artifact pattern, named so the pattern matches it."""
    files: list[str] = []
    for pattern in patterns:
        name = f"artifact{pattern.rsplit('*', 1)[-1]}" if "*" in pattern else pattern
        if name not in files:
            files.append(name)
    return files


def _cli_tests(n: dict[str, str], vectors: list[_Vector], module: str = "api_client", cls: str = "Api") -> str:
    """The generated CLI tests: a fake executable asserts the vector, the bound, the sandbox and the artifacts."""
    sid = n["spec_id"]
    first = vectors[0]
    argv_fake = 'printf "%s\\\\n" "$@" > "$RECORD_PATH"'
    parts = [
        f'"""Tests of the {n["Display"]} CLI vectors. SDK behavior is tested by the SDK plugin."""\n',
        "from pathlib import Path\n\n"
        "import pytest\n"
        "from scion_sdk.exceptions import RefusalError\n\n"
        f"from {n['pkg']}.{module} import {cls}\n"
        f"from {n['pkg']}.connector_contracts import CONTRACTS\n\n\n"
        "def _fake(tmp_path: Path, body: str) -> str:\n"
        '    """A fake executable that runs `body` as a shell script."""\n'
        '    script = tmp_path / "fake-cli"\n'
        '    script.write_text("#!/bin/sh\\n" + body + "\\n", encoding="utf-8")\n'
        "    script.chmod(0o755)\n"
        "    return str(script)",
    ]
    calls = {vector.name: f"{cls}().{vector.name}(" + ", ".join(['"x"'] * len(vector.arguments)) + ")" for vector in vectors}
    parts += [
        "",
        "",
        f"# spec: {sid}-R001",
        f'@pytest.mark.spec("{sid}-R001")',
        "def test_each_operation_calls_its_endpoint(tmp_path, monkeypatch):",
        '    record = tmp_path / "argv.txt"',
        f'    monkeypatch.setenv("RECORD_PATH", str(record))',
        _setenvs("    ", n, argv_fake),
    ]
    for vector in vectors:
        body = _with_report(_with_json(argv_fake, vector), vector)
        parts += [
            *([_setenvs("    ", n, body)] if vector.report or vector.format else []),
            f"    {calls[vector.name]}",
            *_collection("    ", "assert record.read_text().splitlines() == [", [json.dumps(t) for t in _vector_tokens(vector)], "]"),
        ]
    parts += [
        "",
        "",
        f"# spec: {sid}-R001",
        f'@pytest.mark.spec("{sid}-R001")',
        "def test_the_run_is_bounded_by_the_timeout_setting(tmp_path, monkeypatch):",
        _setenvs("    ", n, "sleep 30"),
        f'    monkeypatch.setenv("{n["_timeout_env"]}", "1")',
        "    with pytest.raises(RefusalError) as error:",
        f"        {calls[vectors[-1].name]}",
        '    assert error.value.reason == "TIMEOUT"',
        "",
        "",
        f"# spec: {sid}-R001",
        f'@pytest.mark.spec("{sid}-R001")',
        "def test_the_run_is_sandboxed_and_the_sandbox_is_cleaned(tmp_path, monkeypatch):",
        '    record = tmp_path / "sandbox.txt"',
        f'    monkeypatch.setenv("RECORD_PATH", str(record))',
        _setenvs("    ", n, _with_report(_with_json('pwd > "$RECORD_PATH"', vectors[-1]), vectors[-1])),
        f"    {calls[vectors[-1].name]}",
        "    sandbox = Path(record.read_text().strip())",
        "    assert sandbox != Path.cwd()",
        "    assert not sandbox.exists()",
    ]
    artifact_files = _artifact_files(first.artifacts)
    body = "printf raw > result.raw"
    if first.inputs:
        body = "; ".join(f"cat {file} > \"$RECORD_PATH\"" for file in first.inputs)
        body += "; " + "; ".join(f"printf raw > {file}.raw" for file in first.inputs)
    elif artifact_files:
        body = "; ".join(f"printf raw > {file}" for file in artifact_files)
    parts += [
        "",
        "",
        f"# spec: {sid}-R001",
        f'@pytest.mark.spec("{sid}-R001")',
        "def test_artifacts_are_collected_from_the_sandbox(tmp_path, monkeypatch):",
        '    record = tmp_path / "input.txt"',
        f'    monkeypatch.setenv("RECORD_PATH", str(record))',
        _setenvs("    ", n, _with_report(_with_json(body, first), first)),
        f"    result = {calls[first.name]}",
    ]
    if first.inputs:
        parts += ['    assert record.read_text() == "x"']
    # The assertion names exactly the files the declared patterns collect: the
    # fake writes the files, the client keeps the ones the patterns match.
    written = [f"{file}.raw" for file in first.inputs] if first.inputs else list(artifact_files)
    expected = {
        name: "raw"
        for name in written
        if any(fnmatch.fnmatch(name, pattern) for pattern in first.artifacts)
    }
    pairs = [f"{json.dumps(key)}: {json.dumps(value)}" for key, value in expected.items()]
    parts += _collection("    ", 'assert result["artifacts"] == {', pairs, "}")
    for vector in vectors:
        if not vector.report:
            continue
        passing = _report_document(vector, False)[1]
        failing = _report_document(vector, True)[1]
        parts += [
            "",
            "",
            f"# spec: {sid}-R001",
            f'@pytest.mark.spec("{sid}-R001")',
            f"def test_{vector.name}_maps_each_report_case_to_its_verdict(tmp_path, monkeypatch):",
            _setenvs("    ", n, _with_json(_report_script(vector, False), vector)),
            f"    passing = {calls[vector.name]}",
            *_collection("    ", 'assert passing["cases"] == [', [_py_literal(row) for row in passing], "]"),
            _setenvs("    ", n, _with_json(_report_script(vector, True), vector)),
            f"    failing = {calls[vector.name]}",
            *_collection("    ", 'assert failing["cases"] == [', [_py_literal(row) for row in failing], "]"),
        ]
    for vector in vectors:
        if not vector.format:
            continue
        _document_text, document = _json_document(vector)
        parts += [
            "",
            "",
            f"# spec: {sid}-R001",
            f'@pytest.mark.spec("{sid}-R001")',
            f"def test_{vector.name}_returns_the_parsed_json_stdout(tmp_path, monkeypatch):",
            _setenvs("    ", n, _json_script(vector)),
            f"    result = {calls[vector.name]}",
        ]
        head = '    assert result["data"] == '
        one = _py_literal(document)
        if len(head) + len(one) <= 88:
            parts.append(head + one)
        else:
            items = [f"{json.dumps(key)}: {_row_element(item, '        ')}" for key, item in document.items()]
            parts.append(head + "{")
            parts += [f"        {item}," for item in items]
            parts.append("    }")
        parts += [
            "",
            "",
            f"# spec: {sid}-R002",
            f'@pytest.mark.spec("{sid}-R002")',
            f"def test_{vector.name}_refuses_stdout_that_is_no_json(tmp_path, monkeypatch):",
            _setenvs("    ", n, "printf 'not json'"),
            "    with pytest.raises(RefusalError) as error:",
            f"        {calls[vector.name]}",
            '    assert error.value.reason == "OUTPUT_INVALID"',
        ]
    parts += [
        "",
        "",
        f"# spec: {sid}-R002",
        f'@pytest.mark.spec("{sid}-R002")',
        "def test_every_contract_step_declares_its_refusals():",
        "    for contract in CONTRACTS:",
        "        for step in contract.steps:",
        '            assert step.refusals, f"{contract.task}: {step.tool} declares no refusal"',
    ]
    guarded = next((vector for vector in vectors if vector.arguments), None)
    if guarded:
        parts += [
            "",
            "",
            f"# spec: {sid}-R002",
            f'@pytest.mark.spec("{sid}-R002")',
            "def test_an_empty_argument_refuses_before_the_run(tmp_path, monkeypatch):",
            '    record = tmp_path / "argv.txt"',
            '    monkeypatch.setenv("RECORD_PATH", str(record))',
            _setenvs("    ", n, argv_fake),
            "    with pytest.raises(RefusalError) as error:",
        ]
        parts += _collection("        ", f"{cls}().{guarded.name}(", ['""'] * len(guarded.arguments), ")")
        parts += [
            '    assert error.value.reason == "INVALID_ARGUMENT"',
            "    assert not record.exists()",
        ]
    parts += [""]
    return "\n".join(parts)


def _report_document(vector: _Vector, failing: bool) -> tuple[str, list[dict[str, str]]]:
    """A minimal valid report for a vector that declares one, and the verdicts it must map to:
    one passing case, plus one failing case when `failing` (US-CONNECTOR-BUILDER-R031)."""
    assert vector.report is not None
    cases = [("a.B.ok", "pass")] + ([("a.B.bad", "fail")] if failing else [])
    if vector.report[0] == "junit":
        body = "".join(
            f'<testcase classname="a.B" name="{name.rsplit(".", 1)[1]}">' + ('<failure message="x"/>' if verdict == "fail" else "") + "</testcase>"
            for name, verdict in cases
        )
        return f"<testsuite>{body}</testsuite>", [{"name": name, "verdict": verdict} for name, verdict in cases]
    _kind, _file, path, name_field, status_field = vector.report
    items = [{name_field: f"case_{name.rsplit('.', 1)[1]}", status_field: "passed" if verdict == "pass" else "failed"} for name, verdict in cases]
    document: Any = items
    for step in reversed([part for part in path.split(".") if part]):
        document = {step: document}
    expected = [{"name": f"case_{name.rsplit('.', 1)[1]}", "verdict": verdict} for name, verdict in cases]
    return json.dumps(document, separators=(",", ":")), expected


def _report_script(vector: _Vector, failing: bool = False) -> str:
    """The shell the fake executable runs to write the vector's report file; empty without a report."""
    if not vector.report:
        return ""
    document, _expected = _report_document(vector, failing)
    return f"printf '%s' '{document}' > {vector.report[1]}"


def _with_report(body: str, vector: _Vector) -> str:
    """`body` followed by the report the vector declares, so the run finds its report."""
    script = _report_script(vector)
    return f"{body}; {script}" if script else body


def _json_document(vector: _Vector) -> tuple[str, Any]:
    """The minimal JSON document a vector that declares `format: json` writes on stdout
    (US-CONNECTOR-BUILDER-R047): one record at the declared records_path, its ID at the
    declared id_field. Returns the JSON text the fake prints and the parsed value."""
    assert vector.format == "json" and vector.records_path and vector.id_field
    record: Any = "fake-id"
    for part in reversed(vector.id_field.split(".")):
        record = {part: record}
    document: Any = [record]
    for part in reversed(vector.records_path.split(".")[1:]):
        document = {part: document}
    return json.dumps(document, separators=(",", ":")), document


def _json_script(vector: _Vector) -> str:
    """The shell the fake executable runs to write the vector's JSON document on stdout;
    empty when the vector declares no format."""
    if not vector.format:
        return ""
    document, _expected = _json_document(vector)
    return f"printf '%s' '{document}'"


def _with_json(body: str, vector: _Vector) -> str:
    """`body` followed by the JSON document the vector prints, so the run's parse finds it."""
    script = _json_script(vector)
    return f"{body}; {script}" if script else body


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
        for operation in upstream.operations:
            lines.append(f"- `{tool_name(upstream.prefix, operation.name)}`: {operation.risk}. {_clean(operation.summary)}.")
    if model["vectors"]:
        lines += ["", "## Vectors"]
        for vector in model["vectors"]:
            lines.append(f"- `{tool_name(n['short_snake'], vector.name)}`: {_clean(vector.summary)}.")
    return "\n".join(lines) + "\n"


def _prompt_docs(n: dict[str, str], model: dict[str, Any]) -> dict[str, str]:
    """The operator and steward prompts: the served tools, the declared reads and the approval rule."""
    tools = [f"{tool_name(upstream.prefix, operation.name)}" for upstream in model["upstreams"] for operation in upstream.operations]
    tools += [f"{tool_name(n['short_snake'], vector.name)}" for vector in model["vectors"]]
    approval = [
        f"{tool_name(upstream.prefix, operation.name)}"
        for upstream in model["upstreams"]
        for operation in upstream.operations
        if operation.risk in ("write", "destructive")
    ]
    approval += [
        f"{tool_name(n['short_snake'], vector.name)}"
        for vector in model["vectors"]
        if vector.name.split("_", 1)[0] not in READ_TOKENS
    ]
    reads = [source_id for source_id, _tool, _cls, _instance in model["located"]]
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

    rows = [(f"`{tool_name(upstream.prefix, operation.name)}`", _clean(operation.summary)) for upstream in model["upstreams"] for operation in upstream.operations]
    rows += [(f"`{tool_name(n['short_snake'], vector.name)}`", _clean(vector.summary)) for vector in model["vectors"]]
    config: list[tuple[str, str, str]] = []
    for upstream in model["upstreams"]:
        config.append((f"`{upstream.url_env}`", "Endpoint", f"The {upstream.prefix} API base URL."))
        for source_id, instance in model["instances"].get(upstream.prefix, []):
            config.append((f"`{instance}`", "Endpoint", f"The base URL of the `{source_id}` instance."))
        if upstream.auth == "bearer":
            config.append((f"`{upstream.token_env}`", "Credential (server-side only)", "The bearer token the SDK sends; replace the scheme in `auth.py` to match the provider."))
        elif upstream.auth == "api_key":
            config.append((f"`{upstream.token_env}`", "Credential (server-side only)", f"The API key the SDK sends in the `{upstream.key_param}` query parameter."))
    if model["vectors"] and n["_binaries"]:
        for name, (env, _default) in n["_binaries"].items():
            config.append((f"`{env}`", "Executable", f"The `{name}` command the run executes; unset uses the brief's default."))
    elif model["vectors"]:
        config.append((f"`{n['_command_env']}`", "Executable", "The CLI command the run executes; unset uses the brief's default."))
    if model["vectors"]:
        config.append((f"`{n['_timeout_env']}`", "Seconds", "The bound of one run; expired runs are killed with a typed refusal."))
    overview = (
        f"The connector serves the {n['Display']} API over MCP, one tool per operation, one prefix per upstream. "
        "The SDK serves everything over MCP: tools, prompts, skills, ontology resources and the "
        "data-source declaration (`connector://resources`)."
        if model["upstreams"]
        else f"The connector serves the {n['Display']} CLI vectors over MCP: every run is bounded, "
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
        "The SDK serves one tool per operation, named `<prefix>_<method>`, one prefix per upstream. "
        "The HTTP verb sets the risk class: GET reads, PUT and POST write, DELETE asks for confirmation."
        if model["upstreams"]
        else f"The SDK serves one tool per vector, named `{n['short_snake']}_<vector>`."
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


def _data_model(n: dict[str, str], model: dict[str, Any]) -> str:
    """`data-model.md`: the record classes with their catalog parents and sources, and the join
    properties of the ontology block (US-CONNECTOR-BUILDER-R037)."""
    sid, pkg = n["spec_id"], n["pkg"]
    lines = [
        f"# {sid} — Data model",
        "",
        f"The records below are the types this connector adds. The row that defines each type is `{sid}-R001`; "
        "the classes and join properties are declared in the ontology block of "
        f"`{pkg}/ontology/{n['short']}.ttl`.",
        "",
        "## Record classes",
        "",
    ]
    by_class: dict[str, list[tuple[str, str]]] = {}
    for source_id, tool, cls, _instance in model["located"]:
        by_class.setdefault(cls, []).append((source_id, tool))
    seen: set[str] = set()
    for record in model["records"]:
        if record.cls in seen:
            continue
        seen.add(record.cls)
        parents = ", ".join(f"`{parent}`" for parent in record.parents)
        lines.append(f"- `{record.cls}` ({record.label}) rolls up onto {parents}.")
        for source_id, tool in by_class.get(record.cls, []):
            spec = model["source_specs"].get(source_id)
            if spec:
                mapping = ", ".join(f"`{field}` from `{path}`" for field, path in spec["fields"].items())
                lines.append(f"  - Source `{source_id}` read by `{tool}`; the id is `{spec['fields'][spec['id_field']]}`; fields: {mapping}.")
            else:
                lines.append(f"  - Source `{source_id}` read by `{tool}`.")
    lines += ["", "## Ontology", ""]
    if model["properties"]:
        lines.append("Join properties the ontology declares:")
        lines.append("")
        for prop in model["properties"]:
            lines.append(f"- `{prop.name}` joins `{prop.domain}` onto the core class `{prop.local}`.")
    else:
        lines.append("The ontology declares the record classes above and no join property.")
    return "\n".join(lines) + "\n"


def _brief_text(brief: dict[str, Any]) -> str:
    """The canonical text of the brief the tree commits: stable for one brief, so a regeneration is idempotent."""
    import yaml

    return yaml.safe_dump(brief, sort_keys=False, allow_unicode=True, width=100)


def tree(brief: dict[str, Any], catalog: Path | None = None, workspace: Path | None = None, regenerate: bool = False) -> dict[str, str]:
    """Every generated file as relative path -> text, from one validated brief.

    Before the brief renders, the overlap search refuses a connector the fleet
    already covers (US-CONNECTOR-BUILDER-R020.9) and the two name lookups refuse
    a taken or uncheckable name (US-CONNECTOR-BUILDER-R020.2). `regenerate` renders the
    tree of a repository the organization already holds (US-CONNECTOR-BUILDER-R020.18): the
    name is its own, so the overlap search and the two name lookups do not run.
    """
    declared = load_catalog(catalog)
    n = _names(brief)
    # The CLI recipe's environment names land in `n` before the model: the model
    # locates every CLI vector on its command environment (US-CONNECTOR-BUILDER-R020.12).
    recipe = brief.get("cli") or {}
    n["_cli"] = str(recipe.get("command", ""))
    n["_command_env"] = str(recipe.get("command_env") or f"{n['upper']}_COMMAND")
    n["_timeout_env"] = str(recipe.get("timeout_env") or f"{n['upper']}_TIMEOUT")
    n["_timeout"] = int(recipe.get("timeout", 60))
    n["_binaries"] = {
        str(name): (str(raw.get("command_env") or f"{n['upper']}_{str(name).upper()}_COMMAND"), str(raw["command"]))
        for name, raw in (recipe.get("binaries") or {}).items()
    }
    model = _model(brief, n, declared)
    if not regenerate:
        require_free(workspace, str(brief["name"]), tuple(record.cls for record in model["records"]))
        _check_fleet(n["fleet"])
    cli = not model["upstreams"]
    mixed = bool(model["upstreams"] and model["vectors"])
    cli_class = f"{_camel(n['short_snake'])}Cli"
    n["clients"] = "Api" if cli else ", ".join(upstream.client for upstream in model["upstreams"])
    n["joins"] = str(len(model["joins"]))
    n["cross_section"] = _cross_section(n, model["joins"])
    n["_sources"] = _sources(n, model)
    pkg, fleet = n["pkg"], n["fleet"]
    deps = [f'"scion-sdk[mcp]>={SDK_FLOOR},<{SDK_CAP}"', f'"rdflib>={RDFLIB_FLOOR}"']
    if not cli:
        deps.insert(1, f'"httpx>={HTTPX_FLOOR}"')
    if any(vector.report and vector.report[0] == "junit" for vector in model["vectors"]):
        deps.append(f'"defusedxml>={DEFUSEDXML_FLOOR}"')
    pyproject = PYPROJECT.format(**n).replace(
        f'description = "MCP connector for {n["Display"]}."', f'description = "{brief["description"]}"'
    ).replace(
        f'dependencies = ["scion-sdk[mcp]>={SDK_FLOOR},<{SDK_CAP}"]',
        "dependencies = [" + ", ".join(deps) + "]",
    )
    # The contracts package: one module per resource, the aggregator, the locations
    # module and the declaration entry. The KISS cap holds per module (US-CONNECTOR-
    # BUILDER-R020.7): no contracts module may exceed it, and the scaffold refuses
    # to write a tree any module of which does.
    contracts_files = _contracts(n, model)
    for path, text in sorted(contracts_files.items()):
        held = len(text.splitlines())
        if held > CONTRACTS_CAP:
            raise BriefError(
                "BRIEF_CONTRACTS_OVER_CAP",
                f"{path} holds {held} lines; the KISS cap is {CONTRACTS_CAP} per contracts module",
            )
    files: dict[str, str] = {
        "pyproject.toml": pyproject,
        "AGENTS.md": AGENTS.format(**n),
        "CLAUDE.md": CLAUDE_MD,
        ".pre-commit-config.yaml": PRECOMMIT,
        ".github/spec-dashboard.json": SPEC_DASHBOARD.format(**n),
        "docs/index.md": DOCS_INDEX.format(**n),
        f"{pkg}/__init__.py": _init(
            n,
            ["Api"] if cli else [upstream.client for upstream in model["upstreams"]] + ([cli_class] if mixed else []),
            ["get_client"] if cli else [upstream.getter for upstream in model["upstreams"]] + (["get_cli_client"] if mixed else []),
            [n["short_snake"]] if cli else [upstream.prefix for upstream in model["upstreams"]] + ([n["short_snake"]] if mixed else []),
            cli_class if mixed else None,
        ),
        f"{pkg}/__main__.py": MAIN,
        f"{pkg}/api_client.py": _cli_api_client(n, model["vectors"]) if cli else _rest_api_client(n, model["upstreams"]),
        f"{pkg}/auth.py": _cli_auth(n) if cli else _rest_auth(n, model["upstreams"], cli_class if mixed else None),
        f"{pkg}/connector_sources.py": n["_sources"],
        **contracts_files,
        f"{pkg}/skills/{n['short']}-operations/SKILL.md": _skill(n, model),
        f"{pkg}/skills/{fleet}-development/SKILL.md": DEVELOPMENT_SKILL.format(**n),
        f"{pkg}/ontology/{n['short']}.ttl": _ontology(n, model),
        "tests/test_api_client.py": _cli_tests(n, model["vectors"]) if cli else _rest_tests(n, model["upstreams"]),
        **(
            {
                f"{pkg}/cli_client.py": _cli_api_client(n, model["vectors"], cli_class),
                "tests/test_cli_client.py": _cli_tests(n, model["vectors"], "cli_client", cli_class),
            }
            if mixed
            else {}
        ),
        "tests/test_ontology.py": _ontology_test(n, model),
        ".specify/memory/constitution.md": CONSTITUTION.format(**n),
        "specs/README.md": f"# Specifications\n\n- [`{n['spec_id']}`]({fleet}/spec.md) — {n['Display']} connector tools.\n",
        ".gitignore": GITIGNORE,
    }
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
    import scaffold_rows

    guard = (
        any(vector.arguments for vector in model["vectors"])
        if cli
        else any(
            param.place == "path" for upstream in model["upstreams"] for operation in upstream.operations for param in operation.params
        )
    )
    rows = scaffold_rows.brief_rows(
        n,
        guard,
        len(model["joins"]),
        max(1, len(model["upstreams"])),
        cli,
        authed=any(upstream.auth != "none" for upstream in model["upstreams"]),
        reported=any(vector.report for vector in model["vectors"]),
        json_stdout=any(vector.format for vector in model["vectors"]),
        cli_section=mixed,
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
    out[BRIEF_PATH] = _brief_text(brief)
    out[f"specs/{fleet}/data-model.md"] = _data_model(n, model)
    check_ontologies(out, declared)
    out[MANIFEST_PATH] = json.dumps(sorted([*out, ]), indent=2) + "\n"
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



# --- The lockfile (US-CONNECTOR-BUILDER-R020.14) -------------------------------------


def _uv(repo: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    """One `uv` call in the generated repository; a missing executable refuses."""
    uv = shutil.which("uv")
    if uv is None:
        raise BriefError("LOCK_UNAVAILABLE", "uv is not installed: the generated repository cannot ship its uv.lock")
    return subprocess.run([uv, *arguments], cwd=repo, capture_output=True, text=True, timeout=600, check=False)


def check_lock(repo: Path) -> None:
    """Refuse a generated repository whose `uv.lock` is absent or stale.

    The organization pipeline runs `uv sync --frozen`, which fails on both.
    """
    if not (repo / "uv.lock").is_file():
        raise BriefError("LOCK_ABSENT", f"{repo}: uv.lock is absent; the pipeline's `uv sync --frozen` has nothing to install")
    run = _uv(repo, "lock", "--check")
    if run.returncode != 0:
        raise BriefError("LOCK_STALE", f"{repo}: uv.lock does not match pyproject.toml: {(run.stdout + run.stderr).strip()}")


def lock(repo: Path) -> None:
    """The step after scaffolding: write the repository's `uv.lock`, then validate it."""
    run = _uv(repo, "lock")
    if run.returncode != 0:
        raise BriefError("LOCK_FAILED", f"{repo}: uv lock failed: {(run.stdout + run.stderr).strip()}")
    check_lock(repo)
