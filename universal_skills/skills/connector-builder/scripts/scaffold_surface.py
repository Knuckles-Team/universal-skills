"""Render the files that depend on the operation list (US-CONNECTOR-BUILDER-R015.3, R015.4).

`scaffold_connector.py <fleet> --openapi <spec>` (or `--spec-surface <list>`) calls
`render` with the operations from `api_surface.py`. The result replaces the sample
`Api` class and every generated file that names the sample operations: the client
tests, the declared sources, the tool-use contracts, the prompts and the skill.
The server, auth, ontology and release files are not touched.
"""

from __future__ import annotations

import ast
import json
from typing import Any

from api_surface import Operation, Param, SurfaceError, snake
from scaffold_standard import refusal_fields

_SAMPLES = {"str": '"x"', "int": "1", "float": "1.0", "bool": "True", "list[Any]": "[]", "dict[str, Any]": "{}", "Any": '"x"'}
_VERB_CALL = {"GET": "get", "HEAD": "head", "POST": "post", "PUT": "put", "PATCH": "patch", "DELETE": "delete"}
_APPROVAL = ("write", "destructive")
#: The column limit ruff reads when the generated repository ships no `[tool.ruff]`.
LINE_LIMIT = 88


def tool_name(prefix: str, method: str) -> str:
    """The served tool name: the SDK does not double a prefix the method already carries
    (`scion_sdk.mcp._method_introspect._tool_name`), so the contracts name the tool the same way."""
    if method == prefix or method.startswith(f"{prefix}_"):
        return method
    return f"{prefix}_{method}"


def py_literal(value: Any) -> str:
    """A Python literal in the shape ruff-format keeps: double quotes, `True`, no trailing comma."""
    if isinstance(value, bool):
        return "True" if value else "False"
    if isinstance(value, (int, float)):
        return repr(value)
    if value is None:
        return "None"
    if isinstance(value, str):
        text = json.dumps(value, ensure_ascii=False)
        # ruff-format keeps double quotes unless the text holds a double quote and no single one.
        if '\\"' in text and "'" not in value and "\\" not in text.replace('\\"', ""):
            return "'" + value + "'"
        return text
    if isinstance(value, dict):
        return "{" + ", ".join(f"{json.dumps(key)}: {py_literal(item)}" for key, item in value.items()) + "}"
    if isinstance(value, list):
        return "[" + ", ".join(py_literal(item) for item in value) + "]"
    raise SurfaceError("SURFACE_INVALID_OPERATION", f"the value {value!r} has no literal shape")


def _clean(text: str, limit: int = 160) -> str:
    """Docstring-safe summary text: one line, no quotes, backslashes or braces."""
    out = " ".join(text.split()).replace("\\", "/").replace('"', "'").replace("{", "(").replace("}", ")")
    out = out.rstrip(".")
    return (out if len(out) <= limit else out[:limit].rstrip()).rstrip(".")


def _signature(params: tuple[Param, ...]) -> str:
    parts = ["self"]
    for param in params:
        parts.append(f"{param.name}: {param.type}" if param.required else f"{param.name}: {param.type} | None = None")
    return ", ".join(parts)


def _def(operation: Operation) -> list[str]:
    """The `def` line, wrapped the way the formatter wraps it when it exceeds the line limit."""
    one = f"    def {operation.name}({_signature(operation.params)}) -> dict[str, Any]:"
    if len(one) <= 88:
        return [one]
    inner = f"        {_signature(operation.params)}"
    if len(inner) <= 88:
        return [f"    def {operation.name}(", inner, "    ) -> dict[str, Any]:"]
    args = ["self"] + [f"{p.name}: {p.type}" if p.required else f"{p.name}: {p.type} | None = None" for p in operation.params]
    return [f"    def {operation.name}("] + [f"        {arg}," for arg in args] + ["    ) -> dict[str, Any]:"]


def _path_literal(operation: Operation) -> str:
    path = operation.path
    for param in operation.params:
        if param.place == "path":
            path = path.replace("{" + param.wire + "}", "{" + param.name + "}")
    return f'f"{path}"' if "{" in path else f'"{path}"'


def _request_args(operation: Operation, indent: str) -> list[str]:
    """The query and body argument lines of one operation at `indent`."""
    query = [p for p in operation.params if p.place == "query"]
    body = [p for p in operation.params if p.place == "body"]
    lines: list[str] = []
    # A constant on a body-less verb rides the query string, never a JSON body (US-CONNECTOR-BUILDER-R024).
    bodiless = operation.method in ("GET", "HEAD")
    constants = [f"{json.dumps(k)}: {py_literal(v)}" for k, v in operation.fixed]
    if query or (bodiless and constants):
        lines += _compact_call(indent, "params", (constants if bodiless else []) + [f'"{p.wire}": {p.name}' for p in query])
    if body and operation.body_as_object:
        lines.append(f"{indent}json={body[0].name},")
    elif body or (operation.fixed and not bodiless):
        fields = constants + [f'"{p.wire}": {p.name}' for p in body]
        lines += _compact_call(indent, "json", fields)
    return lines


def _method(operation: Operation, send: bool = False) -> str:
    """One public method. `send` routes the request through the brief flow's `_send` helper, which maps
    the transport failures and the error replies to the typed refusals (US-CONNECTOR-BUILDER-R020.11)."""
    lines = []
    if operation.risk != "read":
        lines.append("    @destructive_operation")
    lines += _def(operation) + [f'        """{operation.method} {operation.path}: {_clean(operation.summary)}."""']
    lines += [f'        _require_id({p.name}, "{p.name}")' for p in operation.params if p.place == "path"]
    lines += _guard_lines(operation, "        ")
    if send:
        lines += [
            "        return _send(",
            f"            self._http.{_VERB_CALL[operation.method]},",
            f"            {_path_literal(operation)},",
            *_request_args(operation, "            "),
            *_decode_lines(operation, "            "),
            "        )",
        ]
        return "\n".join(lines)
    lines += [
        "        return _result(",
        f"            self._http.{_VERB_CALL[operation.method]}(",
        f"                {_path_literal(operation)},",
        *_request_args(operation, "                "),
        "            )",
        "        )",
    ]
    return "\n".join(lines)


#: Each generated client module and the module under `<pkg>/api/` that declares its classes.
CLIENT_MODULES = {"api_client": "api_client_operations", "cli_client": "api_client_cli"}

_COMPOSED = '''"""The {Display} client. Its operations are declared in `api/{module}.py`."""

{imports}

__all__ = [{names}]
'''


def declare_in_api_package(n: dict[str, str], out: dict[str, str]) -> None:
    """Declare every client class under `<pkg>/api/` (US-CONNECTOR-BUILDER-R015.3).

    The fleet effect gate reads each operation's `destructive_operation` declaration
    from the modules of `<pkg>.api`; the client module keeps its import path and
    composes the classes from there."""
    pkg = n["pkg"]
    for stem, module in CLIENT_MODULES.items():
        path = f"{pkg}/{stem}.py"
        if path not in out:
            continue
        body = out[path]
        names = sorted(node.name for node in ast.parse(body).body if isinstance(node, ast.ClassDef))
        line = f"from .api.{module} import {', '.join(names)}"
        if len(line) > 88:
            line = f"from .api.{module} import (\n" + "".join(f"    {name},\n" for name in names) + ")"
        quoted = ", ".join(f'"{name}"' for name in names)
        if len(quoted) > 76:
            quoted = "\n" + "".join(f'    "{name}",\n' for name in names)
        out[f"{pkg}/api/__init__.py"] = f'"""The declared {n["Display"]} API operations."""\n'
        out[f"{pkg}/api/{module}.py"] = body
        out[path] = _COMPOSED.format(Display=n["Display"], module=module, imports=line, names=quoted)


def api_client(n: dict[str, str], operations: list[Operation], source: str) -> str:
    """The `Api` class: one public method per operation."""
    n = {**refusal_fields(), **n}
    writes = any(o.risk != "read" for o in operations)
    guarded = any(p.place == "path" for o in operations for p in o.params)
    imports = "from typing import Any" + (n["refusal_import"] if guarded else "") + "\n"
    if writes:
        imports += ("" if guarded and n["refusal_import"] else "\n") + "from scion_sdk.mcp.destructive import destructive_operation\n"
    guard = (
        'def _require_id(value: Any, name: str = "id") -> None:\n'
        '    """Refuse an empty path argument with the code `connector_contracts.py` declares, before any request."""\n'
        '    if value is None or value == "":\n'
        f"        {n['refusal_raise']}\n\n\n"
        if guarded
        else ""
    )
    methods = "\n\n".join(_method(o) for o in operations)
    return (
        f'"""The {n["Display"]} API operations, generated from {source}. The SDK serves one MCP tool per public method.\n\n'
        "The HTTP verb in each docstring sets the tool's risk class: GET is read-only,\n"
        "every other operation is declared destructive and asks the caller to confirm.\n"
        '"""\n\n'
        f"{imports}\n\n"
        "def _compact(values: dict[str, Any]) -> dict[str, Any]:\n"
        '    """The arguments the caller set; an unset optional argument is not sent."""\n'
        "    return {key: value for key, value in values.items() if value is not None}\n\n\n"
        "def _result(response: Any) -> dict[str, Any]:\n"
        '    """The decoded body, or an empty object for a reply with no body."""\n'
        '    return response.json() if getattr(response, "content", b"") else {}\n\n\n'
        f"{guard}"
        "class Api:\n"
        f'    """One method per {n["Display"]} API operation."""\n\n'
        "    def __init__(self, http: Any) -> None:\n"
        "        self._http = http\n\n"
        f"{methods}\n"
    )


def _sample_call(operation: Operation, empty_path: bool = False) -> tuple[str, dict[str, str]]:
    """The path as sent and the sample arguments; `empty_path` leaves each path argument empty."""
    path, arguments = operation.path, {}
    for param in operation.params:
        if param.place == "path":
            path = path.replace("{" + param.wire + "}", "1")
            arguments[param.name] = '""' if empty_path else '"1"'
        elif param.required:
            arguments[param.name] = _SAMPLES.get(param.type, '"x"')
    return path, arguments


def client_tests(n: dict[str, str], operations: list[Operation]) -> str:
    """One data row per operation, and a test that the class holds exactly those methods."""
    n = {**refusal_fields(), **n}
    rows, guarded = [], []
    for operation in operations:
        path, arguments = _sample_call(operation)
        args = "{" + ", ".join(f'"{k}": {v}' for k, v in arguments.items()) + "}"
        rows.append(f'    ("{operation.name}", "{_VERB_CALL[operation.method]}", "{path}", {args}),')
        if any(p.place == "path" for p in operation.params):
            empty = _sample_call(operation, empty_path=True)[1]
            guarded.append(f'    ("{operation.name}", {{' + ", ".join(f'"{k}": {v}' for k, v in empty.items()) + "}),")
    sid = n["spec_id"]
    text = (
        f'"""Tests of the {n["Display"]} client logic. SDK behavior is tested by the SDK plugin."""\n\n'
        "from unittest.mock import MagicMock\n\n"
        "import pytest\n"
        + ("from scion_sdk.exceptions import RefusalError\n" if guarded else "")
        + "\n"
        f"from {n['pkg']}.api_client import Api\n"
        + (f"from {n['pkg']}.connector_contracts import CONTRACTS\n" if guarded else "")
        + "\n"
        "# (method, HTTP verb, path as sent, arguments)\n"
        "OPERATIONS = (\n" + "\n".join(rows) + "\n)\n\n\n"
        f"# spec: {sid}-R001\n"
        f'@pytest.mark.spec("{sid}-R001")\n'
        '@pytest.mark.parametrize(("name", "verb", "path", "arguments"), OPERATIONS)\n'
        "def test_each_operation_calls_its_endpoint(name, verb, path, arguments):\n"
        "    http = MagicMock()\n"
        "    getattr(Api(http), name)(**arguments)\n"
        "    call = getattr(http, verb)\n"
        "    call.assert_called_once()\n"
        "    assert call.call_args.args[0] == path\n\n\n"
        f"# spec: {sid}-R001\n"
        f'@pytest.mark.spec("{sid}-R001")\n'
        "def test_the_class_holds_one_public_method_per_operation():\n"
        '    public = sorted(name for name in vars(Api) if not name.startswith("_"))\n'
        "    assert public == sorted(name for name, *_ in OPERATIONS)\n"
    )
    if guarded:
        text += (
            "\n\n# (method, arguments with the path argument empty)\n"
            "GUARDED = (\n" + "\n".join(guarded) + "\n)\n\n\n"
            f"# spec: {sid}-R002\n"
            f'@pytest.mark.spec("{sid}-R002")\n'
            '@pytest.mark.parametrize(("name", "arguments"), GUARDED)\n'
            "def test_an_empty_id_refuses_with_not_found(name, arguments):\n"
            "    declared = {\n"
            "        refusal.code\n"
            "        for contract in CONTRACTS\n"
            "        for step in contract.steps\n"
            "        for refusal in step.refusals\n"
            "    }\n"
            '    assert "NOT_FOUND" in declared\n'
            "    http = MagicMock()\n"
            f"    with pytest.raises({n['refusal_exception']}) as error:\n"
            "        getattr(Api(http), name)(**arguments)\n"
            f"    {n['refusal_assert']}\n"
            "    assert http.method_calls == []\n"
        )
    return text


def sources(n: dict[str, str], operations: list[Operation]) -> tuple[str, list[tuple[str, str]]]:
    """The declared sources (one per single-record read) and (source id, tool) pairs for the locations."""
    found: list[tuple[str, str]] = []
    entries = []
    used: set[str] = set()
    for operation in operations:
        segments = [s for s in operation.path.split("/") if s]
        if operation.method != "GET" or not segments or not segments[-1].startswith("{"):
            continue
        static_parts = [s for s in segments if not s.startswith("{")]
        source_id = f"{n['short_snake']}_{snake(static_parts[-1]) if static_parts else 'record'}"
        while source_id in used:
            source_id = f"{source_id}_{operation.name}"
        used.add(source_id)
        tool = f"{n['short_snake']}_{operation.name}"
        found.append((source_id, tool))
        entries.append(
            f'    source_meta(\n        tool="{tool}",\n        source_id="{source_id}",\n'
            f'        record_type="{n["Class"]}Item",\n        id_field="id",\n'
            f'        ontology_class="{n["Class"]}Item",\n        fields={{"id": "id"}},\n    ),'
        )
    body = "\n".join(entries)
    text = (
        '"""Declared data sources: typed data the SDK reads with `load_declaration`."""\n\n'
        "from scion_sdk.ingest.live_declaration import source_meta\n\n"
        "SCHEMA_VERSION = 1\n\n"
        f"SOURCES = (\n{body}{chr(10) if body else ''})\n"
    )
    return text, found


def _groups(operations: list[Operation]) -> dict[str, list[Operation]]:
    groups: dict[str, list[Operation]] = {}
    for operation in operations:
        groups.setdefault(operation.resource, []).append(operation)
    return groups


def call_lines(indent: str, function: str, args: list[str]) -> list[str]:
    """`<indent><function>(<args>)` in the three shapes ruff-format keeps: inline, the arguments on
    one indented line, or one argument per line with a trailing comma."""
    one = f"{indent}{function}({', '.join(args)})"
    if len(one) <= LINE_LIMIT:
        return [one]
    inner = f"{indent}    {', '.join(args)}"
    if len(inner) <= LINE_LIMIT:
        return [f"{indent}{function}(", inner, f"{indent})"]
    return [f"{indent}{function}("] + [f"{indent}    {arg}," for arg in args] + [f"{indent})"]


def _guard_lines(operation: Operation, indent: str) -> list[str]:
    """The declared argument guards of one operation, checked before any request is sent."""
    lines: list[str] = []
    for guard in operation.guards:
        arg = str(guard["arg"])
        name = json.dumps(arg)
        if "enum" in guard:
            allowed = [py_literal(value) for value in guard["enum"]]
            members = "(" + ", ".join(allowed) + ("," if len(allowed) == 1 else "") + ")"
            lines += call_lines(indent, "_require_member", [arg, name, members])
        elif "bbox_max_area" in guard:
            lines += call_lines(indent, "_require_bbox_area", [arg, name, py_literal(guard["bbox_max_area"])])
        else:
            bounds = [py_literal(guard.get("min")), py_literal(guard.get("max"))]
            lines += call_lines(indent, "_require_range", [arg, name, *bounds])
    return lines


def _decode_lines(operation: Operation, indent: str) -> list[str]:
    """The `decode=` argument of an operation whose documented reply is not JSON."""
    if operation.media == "text":
        return [f"{indent}decode=_text,"]
    if operation.media == "csv":
        columns = [f"{json.dumps(name)}: {kind}" for name, kind in operation.columns]
        header = dict(operation.header)
        extra = [f"{key}={py_literal(header[key])}" for key in ("skip", "match", "stop") if key in header]
        return _dict_call(indent, "decode", "_csv_rows", columns, extra)
    return []


def _compact_call(indent: str, label: str, fields: list[str]) -> list[str]:
    """`<indent><label>=_compact({...}),` in the shapes ruff-format keeps."""
    return _dict_call(indent, label, "_compact", fields)


def _dict_call(indent: str, label: str, function: str, fields: list[str], extra: list[str] | None = None) -> list[str]:
    """`<indent><label>=<function>({...}),` in the shapes ruff-format keeps.

    Inline while the whole call fits the column limit; else the dictionary on its
    own line; else the dictionary exploded one field per line. A call ruff would
    re-write is a file the scaffold did not finish rendering.
    """
    text = "{" + ", ".join(fields) + "}"
    tail = "".join(f", {item}" for item in extra or [])
    one = f"{indent}{label}={function}({text}{tail}),"
    if len(one) <= LINE_LIMIT:
        return [one]
    own = f"{indent}    {text}{tail}"
    if len(own) <= LINE_LIMIT:
        return [f"{indent}{label}={function}(", own, f"{indent}),"]
    return (
        [f"{indent}{label}={function}(", f"{indent}    {{"]
        + [f"{indent}        {field}," for field in fields]
        + [f"{indent}    }}" + ("," if extra else "")]
        + [f"{indent}    {item}," for item in extra or []]
        + [f"{indent}),"]
    )


def _field(indent: str, label: str, items: list[str]) -> list[str]:
    """`label=(items)` as one line when it fits, else one item per line with a trailing comma."""
    one = f"{indent}{label}=({', '.join(items)}{',' if len(items) == 1 else ''}),"
    if len(one) <= LINE_LIMIT:
        return [one]
    return [f"{indent}{label}=("] + [f"{indent}    {item}," for item in items] + [f"{indent}),"]


def _quoted(values: list[str]) -> list[str]:
    return [json.dumps(v) for v in values]


def contracts(n: dict[str, str], operations: list[Operation], located: list[tuple[str, str]]) -> str:
    """The tool-use contracts, links, data locations and roles: one task per resource group."""
    prefix, short = n["short_snake"], n["short"]
    tasks, body, links = [], [], []
    refusing = False
    for resource, group in _groups(operations).items():
        task = f"{short}-{resource.replace('_', '-')}"
        tasks.append(task)
        steps = []
        for operation in group:
            params = [p.name for p in operation.params if p.required]
            step = ["            ToolStep(", f'                "{tool_name(prefix, operation.name)}",'] + _field("                ", "params", _quoted(params))
            step.append('                result=("id",),')
            if any(p.place == "path" for p in operation.params):
                refusing = True
                step.append('                refusals=(Refusal("NOT_FOUND", "no record has the id"),),')
            steps += step + ["            ),"]
        body.append(f'    ToolUseContract(\n        "{task}",\n        (\n' + "\n".join(steps) + "\n        ),\n    ),")
        link = ["    SurfaceLink(", f'        "{task}",']
        link += _field("        ", "tools", _quoted([tool_name(prefix, o.name) for o in group]))
        link += [f'        prompts=("{short}-operator", "{short}-steward"),', f'        skills=("{short}-operations",),', "    ),"]
        links.append("\n".join(link))
    if located:
        locations = ["LOCATIONS = ("]
        for sid, tool in located:
            locations += [
                "    DataLocation(",
                f'        "{sid}",',
                f'        ("{n["Class"]}Item",),',
                f'        "{n["upper"]}_BASE_URL",',
                f'        "{tool}",',
                '        federation_key="id",',
                "    ),",
            ]
        locations.append(")")
    else:
        locations = ["LOCATIONS = ()"]
    roles = ["ROLES = (", "    BusinessRole(", '        "steward",'] + _field("        ", "tasks", _quoted(tasks)) + ["    ),", ")"]
    names = ["BusinessRole"] + (["DataLocation"] if located else []) + (["Refusal"] if refusing else []) + ["SurfaceLink", "ToolStep", "ToolUseContract"]
    return (
        f'"""What the {n["Display"]} surface declares: tool use, links, data locations and roles.\n\n'
        'The SDK serves these as the `ontology://` contracts resource and answers "how\n'
        'do I do task X" from them. Every tool is called by a step and named by a link.\n'
        '"""\n\n'
        "from scion_sdk.surface_contracts import (\n" + "".join(f"    {name},\n" for name in names) + ")\n\n"
        "CONTRACTS = (\n" + "\n".join(body) + "\n)\n"
        "LINKS = (\n" + "\n".join(links) + "\n)\n" + "\n".join(locations) + "\n" + "\n".join(roles) + "\n"
    )


def skill(n: dict[str, str], operations: list[Operation]) -> str:
    """The operations skill: the tools by group, with the approval rule."""
    lines = []
    for resource, group in _groups(operations).items():
        lines.append(f"\n## {resource.replace('_', ' ').title()}\n")
        lines += [f"- `{n['short_snake']}_{o.name}`: {o.risk}. {_clean(o.summary)}." for o in group]
    return (
        f"---\nname: {n['short']}-operations\nskill_type: skill\ndomain: connector\n"
        f"description: Operate {n['Display']} through its MCP tools. Use when reading or changing {n['Display']} records.\n---\n\n"
        f"# {n['Display']} operations\n\nRead before you change. Ask for approval before any write; delete only after the user confirms.\n"
        + "\n".join(lines)
        + "\n"
    )


def prompt_agents(n: dict[str, str], operations: list[Operation], located: list[tuple[str, str]]) -> dict[str, Any]:
    """The tools, data and guardrails the operator and steward prompts carry."""
    tools = [f"{n['short_snake']}_{o.name}" for o in operations]
    approval = [f"{n['short_snake']}_{o.name}" for o in operations if o.risk in _APPROVAL]
    data = [sid for sid, _ in located]
    return {
        "tools": tools,
        "data": {"reads": data, "writes": data},
        "approval_required": approval,
        "never": ["Change or delete a record the user has not confirmed."],
    }


def render(n: dict[str, str], operations: list[Operation], source: str) -> dict[str, Any]:
    """Every surface-bound file of the connector, plus the agent fields of its prompts."""
    pkg = n["pkg"]
    source_text, located = sources(n, operations)
    return {
        f"{pkg}/api_client.py": api_client(n, operations, source),
        "tests/test_api_client.py": client_tests(n, operations),
        f"{pkg}/connector_sources.py": source_text,
        f"{pkg}/connector_contracts.py": contracts(n, operations, located),
        f"{pkg}/skills/{n['short']}-operations/SKILL.md": skill(n, operations),
        "agent": prompt_agents(n, operations, located),
    }
