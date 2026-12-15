"""Extract the operation surface of an API (US-CONNECTOR-BUILDER-R015.1 to R015.3).

The extractor reads an OpenAPI 3 document, or a recorded operation list, and returns
one `Operation` per API operation in document order. The renderer in
`scaffold_surface.py` turns that list into one `Api` method per operation. Nothing
here sends a request or writes a file.

A recorded operation list is a JSON array of objects with the keys `name`, `method`,
`path`, and optionally `summary`, `query`, `body`, `fixed` and `destructive`. An entry
of `query` or `body` is `name`, `name:type` or `name?:type`: a query argument is optional
and a body argument is required unless its name ends in `?`. `fixed` maps body fields the
operation always sends to their constant values; they are never arguments.
"""

from __future__ import annotations

import json
import keyword
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

METHODS = ("get", "head", "post", "put", "patch", "delete")
READ_METHODS = ("GET", "HEAD")
# Name tokens the SDK treats as destructive (`scion_sdk.mcp.action_dispatch`); a test keeps the two equal.
DESTRUCTIVE_TOKENS = frozenset({
    "deactivate", "delete", "destroy", "drop", "erase", "kill", "prune", "purge", "remove", "revoke",
    "terminate", "truncate", "unassign", "uninstall", "wipe",
})
#: The response media types an operation may document, and the decoder each selects.
_MEDIA = {"application/json": "json", "text/csv": "csv", "text/plain": "text"}
_PLACEHOLDER = re.compile(r"\{([^{}]+)\}")
_PYTHON_TYPES = {
    "string": "str",
    "integer": "int",
    "number": "float",
    "boolean": "bool",
    "array": "list[Any]",
    "object": "dict[str, Any]",
}
_MAX_REF_DEPTH = 8


class SurfaceError(ValueError):
    """The surface cannot be generated; `code` is a stable refusal code."""

    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        super().__init__(f"{code}: {detail}" if detail else code)


@dataclass(frozen=True)
class Param:
    """One argument of an operation: its Python name, wire name, type and place."""

    name: str
    wire: str
    type: str
    required: bool
    place: str  # path, query or body


@dataclass(frozen=True)
class Operation:
    """One API operation."""

    name: str
    method: str
    path: str
    summary: str
    params: tuple[Param, ...]
    destructive: bool = False
    body_as_object: bool = False  # the body is one `body` argument, not one argument per property
    fixed: tuple[tuple[str, Any], ...] = ()  # body fields the operation always sends
    media: str = "json"  # the documented response media type: json, csv or text
    columns: tuple[tuple[str, str], ...] = ()  # the typed columns of a csv reply
    guards: tuple[dict[str, Any], ...] = ()  # declarative argument guards checked before any request
    header: tuple[tuple[str, Any], ...] = ()  # where a csv reply's header row is: skip, match, stop

    @property
    def risk(self) -> str:
        """The risk class the verb and the name set: read, write or destructive, as the SDK serves it."""
        if self.destructive or self.method == "DELETE" or DESTRUCTIVE_TOKENS & set(self.name.split("_")):
            return "destructive"
        return "read" if self.method in READ_METHODS else "write"

    @property
    def resource(self) -> str:
        """The first static path segment: the group the operation belongs to."""
        segments = [s for s in self.path.split("/") if s and not _PLACEHOLDER.fullmatch(s)]
        segments = [s for s in segments if not re.fullmatch(r"v\d+(\.\d+)*", s)]
        return snake(segments[0]) if segments else "root"


def snake(text: str) -> str:
    """A lower-case Python identifier fragment from camelCase, kebab-case or dotted text."""
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", "_", text)
    return re.sub(r"[^a-z0-9]+", "_", spaced.lower()).strip("_")


def _identifier(text: str, what: str) -> str:
    name = snake(text)
    if not name or name[0].isdigit() or keyword.iskeyword(name):
        name = f"{what}_{name}" if name else what
    return name


def _wire_path(path: str) -> str:
    """A recorded route pattern's escapes resolved: the path the client calls.

    A route pattern may escape wire characters with a backslash (an OData
    route escapes its parentheses); the wire path is the unescaped text.
    """
    return re.sub(r"\\(.)", r"\1", path)


def _singular(word: str) -> str:
    if word.endswith("ies"):
        return word[:-3] + "y"
    if word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def _path_name(path: str, wire: str) -> str:
    """The argument name of a path placeholder; a bare `id` is named by the record it identifies."""
    name = _identifier(wire, "arg")
    if name != "id":
        return name
    before = path.split("{" + wire + "}", 1)[0]
    static_parts = [snake(seg) for seg in before.split("/") if seg and not seg.startswith("{") and not re.fullmatch(r"v\d+(\.\d+)*", seg)]
    return f"{_singular(static_parts[-1])}_id" if static_parts else "record_id"


def _path_arg_names(path: str) -> dict[str, str]:
    """Wire name -> argument name of every path placeholder of one path.

    A bare `id` takes its record's name unless that name is another
    placeholder's argument in the same path, where it keeps its own name
    (US-CONNECTOR-BUILDER-R015.1): `/groups/{id}/share/{group_id}` serves
    `id` and `group_id`, never two `group_id`.
    """
    wires = _PLACEHOLDER.findall(path)
    names: dict[str, str] = {}
    taken = {_identifier(wire, "arg") for wire in wires if _identifier(wire, "arg") != "id"}
    for wire in wires:
        if _identifier(wire, "arg") != "id":
            names[wire] = _identifier(wire, "arg")
            continue
        record = _path_name(path, wire)
        names[wire] = record if record not in taken else "id"
    return names


def _fallback_name(method: str, path: str) -> str:
    parts = [method.lower()]
    for segment in (s for s in path.split("/") if s):
        match = _PLACEHOLDER.fullmatch(segment)
        parts.append(f"by_{snake(match.group(1))}" if match else snake(segment))
    return "_".join(p for p in parts if p)


def _resolve(node: Any, document: dict[str, Any], depth: int = 0) -> Any:
    """Follow local `$ref` links; any other reference is refused."""
    while isinstance(node, dict) and "$ref" in node:
        ref = str(node["$ref"])
        if not ref.startswith("#/") or depth > _MAX_REF_DEPTH:
            raise SurfaceError("SURFACE_EXTERNAL_REF", ref)
        target: Any = document
        for part in ref[2:].split("/"):
            target = target.get(part.replace("~1", "/").replace("~0", "~")) if isinstance(target, dict) else None
        if target is None:
            raise SurfaceError("SURFACE_EXTERNAL_REF", ref)
        node, depth = target, depth + 1
    return node


def _type_of(schema: Any, document: dict[str, Any]) -> str:
    schema = _resolve(schema, document) if isinstance(schema, dict) else {}
    kind = schema.get("type")
    if isinstance(kind, list):
        kind = next((k for k in kind if k != "null"), None)
    return _PYTHON_TYPES.get(str(kind), "Any")


def _body_params(operation: dict[str, Any], document: dict[str, Any]) -> tuple[list[tuple[str, str, bool]], bool]:
    """(name, type, required) per body property, and whether the body is one opaque object."""
    body = _resolve(operation.get("requestBody"), document) or {}
    content = body.get("content", {}) if isinstance(body, dict) else {}
    media = content.get("application/json") or next(iter(content.values()), None)
    if media is None:
        return [], False
    schema = _resolve(media.get("schema", {}), document)
    properties = schema.get("properties") if isinstance(schema, dict) else None
    if schema.get("type") not in (None, "object") or not isinstance(properties, dict) or not properties:
        return [("body", "dict[str, Any]", bool(body.get("required")))], True
    required = set(schema.get("required", []))
    return [(wire, _type_of(prop, document), wire in required) for wire, prop in properties.items()], False


def _params(
    path: str, operation: dict[str, Any], shared: list[Any], document: dict[str, Any]
) -> tuple[tuple[Param, ...], bool]:
    found: dict[tuple[str, str], Param] = {}
    names = _path_arg_names(path)
    declared = [_resolve(p, document) for p in [*shared, *operation.get("parameters", [])]]
    for raw in declared:
        if raw.get("in") not in ("path", "query"):
            continue
        place = str(raw["in"])
        found[(place, str(raw["name"]))] = Param(
            names.get(str(raw["name"])) or _path_name(path, str(raw["name"])) if place == "path" else _identifier(str(raw["name"]), "arg"), str(raw["name"]), _type_of(raw.get("schema", {}), document),
            place == "path" or bool(raw.get("required")), place,
        )
    for wire in _PLACEHOLDER.findall(path):
        found.setdefault(("path", wire), Param(names.get(wire) or _path_name(path, wire), wire, "str", True, "path"))
    body, as_object = _body_params(operation, document)
    for wire, kind, required in body:
        found[("body", wire)] = Param(_identifier(wire, "arg"), wire, kind, required, "body")
    return tuple(found.values()), as_object


def _order(params: tuple[Param, ...]) -> tuple[Param, ...]:
    """Required arguments first (path, then the rest), optional ones after, each group in document order."""
    path = [p for p in params if p.place == "path"]
    rest = [p for p in params if p.place != "path"]
    return tuple(path + [p for p in rest if p.required] + [p for p in rest if not p.required])


def _check_params(name: str, params: tuple[Param, ...]) -> None:
    seen: set[str] = set()
    for param in params:
        if param.name in seen or param.name in ("self", "confirm"):
            raise SurfaceError("SURFACE_PARAM_COLLISION", f"{name}: argument {param.name!r}")
        seen.add(param.name)
    if {"action", "params_json"} & seen:
        raise SurfaceError("SURFACE_ACTION_ARGUMENT", f"{name} takes an `action` or `params_json` argument")


def extract_openapi(document: dict[str, Any]) -> list[Operation]:
    """One operation per path and method of an OpenAPI 3 document, in document order."""
    version = str(document.get("openapi", ""))
    if not version.startswith("3."):
        raise SurfaceError("SURFACE_UNSUPPORTED_VERSION", version or "no `openapi` field")
    operations: list[Operation] = []
    for path, item in (document.get("paths") or {}).items():
        item = _resolve(item, document)
        if not isinstance(item, dict):
            continue
        for method in METHODS:
            raw = item.get(method)
            if not isinstance(raw, dict):
                continue
            params, as_object = _params(str(path), raw, item.get("parameters", []), document)
            name = _identifier(str(raw["operationId"]), "op") if raw.get("operationId") else _fallback_name(method, str(path))
            summary = " ".join(str(raw.get("summary") or raw.get("description") or name.replace("_", " ")).split())
            operations.append(
                Operation(name, method.upper(), str(path), summary, _order(params), raw.get("x-destructive") is True, as_object)
            )
    return _validated(operations)


def _recorded_param(entry: str, place: str) -> Param:
    """One `name`, `name:type` or `name?:type` entry of a recorded operation."""
    name, _, kind = str(entry).partition(":")
    optional = name.endswith("?") or place == "query"
    wire = name.removesuffix("?")
    if kind and kind not in _PYTHON_TYPES:
        raise SurfaceError("SURFACE_INVALID_OPERATION", f"{wire}: unknown type {kind!r}")
    return Param(_identifier(wire, "arg"), wire, _PYTHON_TYPES.get(kind, "str"), not optional, place)


def extract_recorded(rows: list[Any]) -> list[Operation]:
    """The operations of a recorded list (see the module text for its keys)."""
    operations = []
    for row in rows:
        if not isinstance(row, dict) or not {"name", "method", "path"} <= set(row):
            raise SurfaceError("SURFACE_INVALID_OPERATION", f"needs name, method and path: {row!r}")
        method, path = str(row["method"]).upper(), _wire_path(str(row["path"]))
        if method.lower() not in METHODS or not path.startswith("/"):
            raise SurfaceError("SURFACE_INVALID_OPERATION", f"{row['name']}: {method} {path}")
        names = _path_arg_names(path)
        params = [Param(names[w], w, "str", True, "path") for w in _PLACEHOLDER.findall(path)]
        params += [_recorded_param(entry, "query") for entry in row.get("query", [])]
        params += [_recorded_param(entry, "body") for entry in row.get("body", [])]
        summary = str(row.get("summary") or str(row["name"]).replace("_", " "))
        fixed = tuple(sorted((row.get("fixed") or {}).items()))
        operations.append(
            Operation(
                _identifier(str(row["name"]), "op"), method, path, summary, _order(tuple(params)),
                row.get("destructive") is True, False, fixed,
                _MEDIA.get(str(row.get("content_type") or "application/json"), "json"),
                tuple((str(k), str(v)) for k, v in (row.get("columns") or {}).items()),
                tuple(row.get("guards") or ()),
                tuple(sorted((row.get("header") or {}).items())),
            )
        )
    return _validated(operations)


def _validated(operations: list[Operation]) -> list[Operation]:
    if not operations:
        raise SurfaceError("SURFACE_NO_OPERATIONS", "the document lists no operation")
    seen: set[str] = set()
    for operation in operations:
        if operation.name in seen:
            raise SurfaceError("SURFACE_DUPLICATE_OPERATION", operation.name)
        if operation.name.startswith("_"):
            raise SurfaceError("SURFACE_INVALID_OPERATION", f"{operation.name} is not a public name")
        seen.add(operation.name)
        _check_params(operation.name, operation.params)
    return operations


def load_surface(source: str | Path) -> list[Operation]:
    """The operations of an OpenAPI document or a recorded list, from a JSON or YAML file."""
    path = Path(source)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise SurfaceError("SURFACE_UNREADABLE", f"{path.name}: {error.strerror}") from None
    try:
        if path.suffix.lower() in (".yml", ".yaml"):
            import yaml

            document = yaml.safe_load(text)
        else:
            document = json.loads(text)
    except (ValueError, ImportError) as error:
        raise SurfaceError("SURFACE_UNREADABLE", f"{path.name}: {type(error).__name__}") from None
    if isinstance(document, list):
        return extract_recorded(document)
    if isinstance(document, dict):
        return extract_openapi(document)
    raise SurfaceError("SURFACE_UNREADABLE", f"{path.name}: expected an OpenAPI document or an operation list")
