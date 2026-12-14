"""Render the files that depend on the operation list (US-CONNECTOR-BUILDER-R015.3, R015.4).

`scaffold_connector.py <fleet> --openapi <spec>` (or `--spec-surface <list>`) calls
`render` with the operations from `api_surface.py`. The result replaces the sample
`Api` class and every generated file that names the sample operations: the client
tests, the declared sources, the tool-use contracts, the prompts and the skill.
The server, auth, ontology and release files are not touched.
"""

from __future__ import annotations

import json
from typing import Any

from api_surface import Operation, Param, snake
from condensed_tools import manifest_entries, served_tools
from scaffold_standard import refusal_fields

_SAMPLES = {"str": '"x"', "int": "1", "float": "1.0", "bool": "True", "list[Any]": "[]", "dict[str, Any]": "{}", "Any": '"x"'}
_VERB_CALL = {"GET": "get", "HEAD": "head", "POST": "post", "PUT": "put", "PATCH": "patch", "DELETE": "delete"}
_APPROVAL = ("write", "destructive")
_LINE = 88


def _escape(value: str) -> str:
    """The text of a Python literal whose runtime value byte-equals `value`.

    A census path or a served tool name can hold a backslash (a NuGet route
    escapes its parentheses with one); written raw it is an invalid escape
    sequence, so every backslash is doubled and the runtime string stays
    byte-equal to its source.
    """
    return value.replace("\\", "\\\\").replace('"', '\\"')


def _pystr(value: str) -> str:
    """A quoted Python string literal for `value`."""
    return f'"{_escape(value)}"'


def _endpoint_line(name: str, literal: str, indent: int = 0) -> list[str]:
    """An endpoint assignment in the shape the formatter holds.

    One line when the whole line fits; wrapped when the wrapped form's first
    line (`name = (`) and the string's own line both fit; bare when the name
    or the string is too long for either — the formatter leaves an
    unbreakable line as it stands.
    """
    pad = " " * indent
    one = f"{pad}{name} = {literal}"
    head = f"{pad}{name} = ("
    inner = f"{pad}    {literal}"
    if len(one) <= 88 or len(head) > 88 or len(inner) > 88:
        return [one]
    return [head, inner, f"{pad})"]


def _truncate_core(core: str, budget: int) -> str:
    """`core` cut to `budget`: whole `_`-separated segments while they fit, a hard cut when even the first does not."""
    if budget < 1:
        return ""
    if len(core) <= budget:
        return core
    parts: list[str] = []
    used = 0
    for part in core.split("_"):
        room = len(part) + (1 if parts else 0)
        if used + room > budget:
            break
        used += room
        parts.append(part)
    return "_".join(parts) if parts else core[:budget]


def _endpoint_name(core: str, literal: str, used: set[str]) -> str:
    """The `endpoint_` constant name for a route core, held on one line whenever the literal leaves room (R015.3).

    The wrapped form is the only shape that lets the path string stand on a
    line without its constant's name, where the privacy gate's HTTP-route
    exemption cannot see it; the single line and the bare unbreakable line
    both keep the name on the path's line. So a name that would push the
    assignment past the formatter's line limit is shortened until it fits —
    whole `_`-separated segments, a numeric suffix when a shortened name
    would collide — and a literal too long to leave room for any name keeps
    the full name and the wrapped form the formatter holds.
    """
    name = f"endpoint_{core}"
    budget = _LINE - len(" = ") - len(literal) - len("endpoint_")
    one = f"{name} = {literal}"
    head = f"{name} = ("
    inner = f"    {literal}"
    wrapped = len(one) > _LINE and len(head) <= _LINE and len(inner) <= _LINE
    if wrapped and budget >= 1:
        name = f"endpoint_{_truncate_core(core, budget)}"
    count = 2
    while name in used:
        if count > 1000:
            raise ValueError(f"endpoint constant names collide for the route core {core!r}")
        suffix = f"_{count}"
        name = f"endpoint_{_truncate_core(core, budget - len(suffix))}{suffix}"
        count += 1
    used.add(name)
    return name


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
        # A lone argument keeps the formatter's trailing comma; several arguments
        # stay on one line without it — a comma there makes the formatter explode them.
        if operation.params:
            return [f"    def {operation.name}(", inner, "    ) -> dict[str, Any]:"]
        return [f"    def {operation.name}(", "        self,", "    ) -> dict[str, Any]:"]
    args = ["self"] + [f"{p.name}: {p.type}" if p.required else f"{p.name}: {p.type} | None = None" for p in operation.params]
    return [f"    def {operation.name}("] + [f"        {arg}," for arg in args] + ["    ) -> dict[str, Any]:"]


def _route_literal(operation: Operation) -> str:
    """The method body's endpoint literal: the source path with parameter names, an f-string when parameterized."""
    path = operation.path
    for param in operation.params:
        if param.place == "path":
            path = path.replace("{" + param.wire + "}", "{" + param.name + "}")
    return f'f"{_escape(path)}"' if "{" in path else _pystr(path)


def _require_line(name: str) -> list[str]:
    """A path-argument guard in the shape the formatter holds: one line, wrapped
    with the arguments on one inner line, exploded one per line when even that
    does not fit."""
    one = f'        _require_id({name}, "{name}")'
    if len(one) <= 88:
        return [one]
    inner = f'            {name}, "{name}"'
    if len(inner) <= 88:
        return ["        _require_id(", inner, "        )"]
    return ["        _require_id(", f"            {name},", f'            "{name}",', "        )"]


def _method(operation: Operation) -> str:
    lines = []
    if operation.risk == "destructive":
        lines.append("    @destructive_operation")
    lines += _def(operation)
    # The docstring carries the summary when it says more than the verb and the
    # path; the route itself lives in the endpoint assignment and in the
    # declaration manifest, never here (R015.3).
    if operation.summary != f"{operation.method} {operation.path}":
        summary = _clean(operation.summary)
        if summary:
            lines.append(f'        """{summary}."""')
    for p in operation.params:
        if p.place == "path":
            lines += _require_line(p.name)
    lines += _endpoint_line("endpoint", _route_literal(operation), 8)
    lines += [
        "        return _result(",
        f"            self._http.{_VERB_CALL[operation.method]}(",
        "                endpoint,",
    ]
    query = [p for p in operation.params if p.place == "query"]
    body = [p for p in operation.params if p.place == "body"]
    if query:
        lines.append("                params=_compact({" + ", ".join(f'"{p.wire}": {p.name}' for p in query) + "}),")
    if body and operation.body_as_object:
        lines.append(f"                json={body[0].name},")
    elif body or operation.fixed:
        fields = [f"{json.dumps(k)}: {v!r}" for k, v in operation.fixed] + [f'"{p.wire}": {p.name}' for p in body]
        lines.append("                json=_compact({" + ", ".join(fields) + "}),")
    lines += ["            )", "        )"]
    return "\n".join(lines)


def api_client(n: dict[str, str], operations: list[Operation], source: str) -> str:
    """The `Api` class: one public method per operation."""
    n = {**refusal_fields(), **n}
    destructive = any(o.risk == "destructive" for o in operations)
    guarded = any(p.place == "path" for o in operations for p in o.params)
    imports = "from typing import Any" + (n["refusal_import"] if guarded else "") + "\n"
    if destructive:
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
        f'"""The {n["Display"]} API operations, generated from {source}. Layer 1: one method per operation.\n\n'
        "The SDK serves the condensed surface at layer 2: one tool per resource\n"
        "with a `method` parameter. The declaration manifest in `__init__.py`\n"
        "names each operation's verb and path; GET is read-only, PUT and POST\n"
        "write, DELETE is destructive and asks the caller to confirm.\n"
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


def _row(indent: str, head: list[str], pairs: list[str]) -> list[str]:
    """One data row `(<head>, {<pairs>})`: inline when the line fits, exploded the way the formatter explodes it."""
    args = "{" + ", ".join(pairs) + "}"
    one = f"{indent}(" + ", ".join([*head, args]) + "),"
    if len(one) <= _LINE:
        return [one]
    lines = [f"{indent}("] + [f"{indent}    {item}," for item in head]
    arg_line = f"{indent}    {args},"
    if len(arg_line) <= _LINE:
        lines.append(arg_line)
    else:
        lines.append(f"{indent}    {{")
        lines += [f"{indent}        {pair}," for pair in pairs]
        lines.append(f"{indent}    }},")
    lines.append(f"{indent}),")
    return lines


def client_tests(n: dict[str, str], operations: list[Operation]) -> str:
    """One data row per operation, and a test that the class holds exactly those methods."""
    n = {**refusal_fields(), **n}
    rows, guarded, routes = [], [], []
    used: set[str] = set()
    for operation in operations:
        path, arguments = _sample_call(operation)
        pairs = [f'"{k}": {v}' for k, v in arguments.items()]
        constant = _endpoint_name(operation.name, _pystr(path), used)
        routes += _endpoint_line(constant, _pystr(path))
        rows += _row("    ", [f'"{operation.name}"', f'"{_VERB_CALL[operation.method]}"', constant], pairs)
        if any(p.place == "path" for p in operation.params):
            empty = _sample_call(operation, empty_path=True)[1]
            guarded += _row("    ", [f'"{operation.name}"'], [f'"{k}": {v}' for k, v in empty.items()])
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
        "# The route each operation sends, with the sample arguments substituted.\n"
        + "\n".join(routes)
        + "\n\n"
        "# (method, HTTP verb, route, arguments)\n"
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


SOURCE_ID_LIMIT = 64


def _bounded_source_id(base: str, name: str, used: set[str]) -> str:
    """A source_id the SDK accepts: inside its identifier bound, unique across SOURCES.

    A colliding base disambiguates with the operation name, truncated against
    the base and then a counter (US-CONNECTOR-BUILDER-R011.6): the value never
    overruns the SDK's 64-char source_id pattern however long the name is, and
    the result stays deterministic for the reproducibility gate.
    """
    if base not in used and len(base) <= SOURCE_ID_LIMIT:
        return base
    stem = base[: SOURCE_ID_LIMIT - 24]
    hint = name[: SOURCE_ID_LIMIT - len(stem) - 1]
    candidate = f"{stem}_{hint}"
    counter = 1
    while candidate in used:
        counter += 1
        tail = f"_{counter}"
        room = max(0, SOURCE_ID_LIMIT - len(stem) - 1 - len(hint) - len(tail))
        candidate = f"{stem}_{hint[:room]}{tail}"
    return candidate


def sources(n: dict[str, str], operations: list[Operation]) -> tuple[str, list[tuple[str, str]]]:
    """The declared sources (one per single-record read) and (source id, served tool) pairs for the locations."""
    by_operation = {
        served.operation.operation_id: tool.name
        for tool in served_tools(operations, prefix=n["short_snake"])
        for served in tool.operations
    }
    found: list[tuple[str, str]] = []
    entries = []
    used: set[str] = set()
    for operation in operations:
        segments = [s for s in operation.path.split("/") if s]
        if operation.method != "GET" or not segments or not segments[-1].startswith("{"):
            continue
        static_parts = [s for s in segments if not s.startswith("{")]
        base = f"{n['short_snake']}_{snake(static_parts[-1]) if static_parts else 'record'}"
        source_id = _bounded_source_id(base, operation.name, used)
        used.add(source_id)
        tool = by_operation[operation.name]
        found.append((source_id, tool))
        entries.append(
            f'    source_meta(\n        tool="{_escape(tool)}",\n        source_id="{source_id}",\n'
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


LINE_LIMIT = 88


def _field(indent: str, label: str, items: list[str]) -> list[str]:
    """`label=(items)` as one line when it fits, else one item per line with a trailing comma."""
    one = f"{indent}{label}=({', '.join(items)}{',' if len(items) == 1 else ''}),"
    if len(one) <= LINE_LIMIT:
        return [one]
    return [f"{indent}{label}=("] + [f"{indent}    {item}," for item in items] + [f"{indent}),"]


def _quoted(values: list[str]) -> list[str]:
    return [json.dumps(v) for v in values]


def contracts(n: dict[str, str], operations: list[Operation], located: list[tuple[str, str]]) -> str:
    """The tool-use contracts, links, data locations and roles: one task per served condensed tool."""
    prefix, short = n["short_snake"], n["short"]
    by_id = {operation.name: operation for operation in operations}
    tasks, body, links = [], [], []
    refusing = False
    for tool in served_tools(operations, prefix=prefix):
        task = f"{short}-{tool.resource.replace('_', '-')}"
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
        step = ["            ToolStep(", f'                "{_escape(tool.name)}",']
        step += _field("                ", "params", _quoted(params))
        step.append('                result=("id",),')
        if guarded:
            refusing = True
            step.append('                refusals=(Refusal("NOT_FOUND", "no record has the id"),),')
        body.append(f'    ToolUseContract(\n        "{_escape(task)}",\n        (\n' + "\n".join(step) + "\n            ),\n        ),\n    ),")
        link = ["    SurfaceLink(", f'        "{_escape(task)}",']
        link += _field("        ", "tools", _quoted([tool.name]))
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
                f'        "{_escape(tool)}",',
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
    """The operations skill: one atomic body describing the served surface, never enumerating it.

    The enumeration lives in the tool-use contracts and the prompts, which name
    every served tool through the SDK's grouping; the skill body stays inside
    the size budget at any operation count and holds no source route.
    """
    return (
        f"---\nname: {n['short']}-operations\nskill_type: skill\ndomain: connector\n"
        f"description: Operate {n['Display']} through its MCP tools. Use when reading or changing {n['Display']} records.\n---\n\n"
        f"# {n['Display']} operations\n\n"
        "The SDK serves this connector as one condensed tool per resource, each with a\n"
        "`method` parameter naming the operations it serves. Discover the current tool\n"
        "list and its `method` values from the server before you call; never assume a\n"
        "stale name or schema. The tool-use contracts and the prompts name every served\n"
        "tool.\n\n"
        "Read before you change. Ask for approval before any write; delete only after\n"
        "the user confirms.\n"
    )


def prompt_agents(n: dict[str, str], operations: list[Operation], located: list[tuple[str, str]]) -> dict[str, Any]:
    """The tools, data and guardrails the operator and steward prompts carry."""
    by_id = {operation.name: operation for operation in operations}
    served = served_tools(operations, prefix=n["short_snake"])
    tools = [tool.name for tool in served]
    approval = [
        tool.name
        for tool in served
        if any(by_id[served_op.operation.operation_id].risk in _APPROVAL for served_op in tool.operations)
    ]
    data = [sid for sid, _ in located]
    return {
        "tools": tools,
        "data": {"reads": data, "writes": data},
        "approval_required": approval,
        "never": ["Change or delete a record the user has not confirmed."],
    }


def _manifest_entry(entry: dict[str, Any], constant: str | None = None) -> list[str]:
    """One manifest entry as the formatter holds it: inline when the line fits, exploded when it does not."""
    path_ref = constant or f"endpoint_{entry['method']}"
    parts = [
        f'"method": {json.dumps(entry["method"])}',
        f'"http": {json.dumps(entry["http"])}',
        f'"path": {path_ref}',
    ]
    if entry.get("owner_approval_required"):
        parts.append('"owner_approval_required": True')
    one = "    {" + ", ".join(parts) + "},"
    if len(one) <= _LINE:
        return [one]
    return ["    {"] + [f"        {part}," for part in parts] + ["    },"]


def module_init(n: dict[str, str], operations: list[Operation]) -> str:
    """The connector module: the served routes, the declaration manifest and the `Connector`.

    The manifest is the declaration the SDK reads at serve time: the method,
    the verb and the wire source path of every operation, with the
    owner-approval flag where the SDK's own rule requires it. The route
    literals sit in `endpoint_`-shaped constants — the shape the privacy
    gate documents as an HTTP route — and the client methods hold their own
    endpoint assignments.
    """
    lines = [
        f'"""MCP connector for {n["Display"]}."""',
        "",
        "from scion_sdk.connector import Connector",
        "",
        "from .api_client import Api",
        "from .auth import get_client",
        "",
        "# The route each operation serves, with the source path's parameter names.",
        "# The SDK reads the manifest below at serve time instead of the docstring.",
    ]
    used: set[str] = set()
    constants: dict[str, str] = {}
    for operation in operations:
        constants[operation.name] = _endpoint_name(operation.name, _pystr(operation.path), used)
        lines += _endpoint_line(constants[operation.name], _pystr(operation.path))
    lines += ["", "MANIFEST = ("]
    for entry in manifest_entries(operations):
        lines += _manifest_entry(entry, constants[entry["method"]])
    lines += [
        ")",
        "",
        "connector = Connector(",
        "    api=Api,",
        "    get_client=get_client,",
        f'    instructions="Operate {n["Display"]}. Read before you change; confirm before you delete.",',
        "    manifest=MANIFEST,",
        ")",
    ]
    return "\n".join(lines) + "\n"


def render(n: dict[str, str], operations: list[Operation], source: str) -> dict[str, Any]:
    """Every surface-bound file of the connector, plus the agent fields of its prompts."""
    pkg = n["pkg"]
    source_text, located = sources(n, operations)
    return {
        f"{pkg}/__init__.py": module_init(n, operations),
        f"{pkg}/api_client.py": api_client(n, operations, source),
        "tests/test_api_client.py": client_tests(n, operations),
        f"{pkg}/connector_sources.py": source_text,
        f"{pkg}/connector_contracts.py": contracts(n, operations, located),
        f"{pkg}/skills/{n['short']}-operations/SKILL.md": skill(n, operations),
        "agent": prompt_agents(n, operations, located),
    }
