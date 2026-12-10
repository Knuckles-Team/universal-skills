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

_SAMPLES = {"str": '"x"', "int": "1", "float": "1.0", "bool": "True", "list[Any]": "[]", "dict[str, Any]": "{}", "Any": '"x"'}
_VERB_CALL = {"GET": "get", "HEAD": "head", "POST": "post", "PUT": "put", "PATCH": "patch", "DELETE": "delete"}
_APPROVAL = ("write", "destructive")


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


def _path_literal(operation: Operation) -> str:
    path = operation.path
    for param in operation.params:
        if param.place == "path":
            path = path.replace("{" + param.wire + "}", "{" + param.name + "}")
    return f'f"{path}"' if "{" in path else f'"{path}"'


def _method(operation: Operation) -> str:
    lines = []
    if operation.risk == "destructive":
        lines.append("    @destructive_operation")
    lines += [
        f"    def {operation.name}({_signature(operation.params)}) -> dict[str, Any]:",
        f'        """{operation.method} {operation.path}: {_clean(operation.summary)}."""',
        "        return _result(",
        f"            self._http.{_VERB_CALL[operation.method]}(",
        f"                {_path_literal(operation)},",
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
    destructive = any(o.risk == "destructive" for o in operations)
    imports = "from typing import Any\n" + ("\nfrom scion_sdk.mcp.destructive import destructive_operation\n" if destructive else "")
    methods = "\n\n".join(_method(o) for o in operations)
    return (
        f'"""The {n["Display"]} API operations, generated from {source}. The SDK serves one MCP tool per public method.\n\n'
        "The HTTP verb in each docstring sets the tool's risk class: GET is read-only,\n"
        "PUT and POST write, DELETE is destructive and asks the caller to confirm.\n"
        '"""\n\n'
        f"{imports}\n\n"
        "def _compact(values: dict[str, Any]) -> dict[str, Any]:\n"
        '    """The arguments the caller set; an unset optional argument is not sent."""\n'
        "    return {key: value for key, value in values.items() if value is not None}\n\n\n"
        "def _result(response: Any) -> dict[str, Any]:\n"
        '    """The decoded body, or an empty object for a reply with no body."""\n'
        '    return response.json() if getattr(response, "content", b"") else {}\n\n\n'
        "class Api:\n"
        f'    """One method per {n["Display"]} API operation."""\n\n'
        "    def __init__(self, http: Any) -> None:\n"
        "        self._http = http\n\n"
        f"{methods}\n"
    )


def _sample_call(operation: Operation) -> tuple[str, dict[str, str]]:
    path, arguments = operation.path, {}
    for param in operation.params:
        if param.place == "path":
            path = path.replace("{" + param.wire + "}", "1")
            arguments[param.name] = '"1"'
        elif param.required:
            arguments[param.name] = _SAMPLES.get(param.type, '"x"')
    return path, arguments


def client_tests(n: dict[str, str], operations: list[Operation]) -> str:
    """One data row per operation, and a test that the class holds exactly those methods."""
    rows = []
    for operation in operations:
        path, arguments = _sample_call(operation)
        args = "{" + ", ".join(f'"{k}": {v}' for k, v in arguments.items()) + "}"
        rows.append(f'    ("{operation.name}", "{_VERB_CALL[operation.method]}", "{path}", {args}),')
    return (
        f'"""Tests of the {n["Display"]} client logic. SDK behavior is tested by the SDK plugin."""\n\n'
        "from unittest.mock import MagicMock\n\n"
        "import pytest\n\n"
        f"from {n['pkg']}.api_client import Api\n\n"
        "# (method, HTTP verb, path as sent, arguments)\n"
        "OPERATIONS = (\n" + "\n".join(rows) + "\n)\n\n\n"
        '@pytest.mark.parametrize(("name", "verb", "path", "arguments"), OPERATIONS)\n'
        "def test_each_operation_calls_its_endpoint(name, verb, path, arguments):\n"
        "    http = MagicMock()\n"
        "    getattr(Api(http), name)(**arguments)\n"
        "    call = getattr(http, verb)\n"
        "    call.assert_called_once()\n"
        "    assert call.call_args.args[0] == path\n\n\n"
        "def test_the_class_holds_one_public_method_per_operation():\n"
        '    public = sorted(name for name in vars(Api) if not name.startswith("_"))\n'
        "    assert public == sorted(name for name, *_ in OPERATIONS)\n"
    )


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


def _tuple(values: list[str]) -> str:
    inner = ", ".join(json.dumps(v) for v in values)
    return f"({inner},)" if len(values) == 1 else f"({inner})"


def _groups(operations: list[Operation]) -> dict[str, list[Operation]]:
    groups: dict[str, list[Operation]] = {}
    for operation in operations:
        groups.setdefault(operation.resource, []).append(operation)
    return groups


def contracts(n: dict[str, str], operations: list[Operation], located: list[tuple[str, str]]) -> str:
    """The tool-use contracts, links, data locations and roles: one task per resource group."""
    prefix, short = n["short_snake"], n["short"]
    tasks, steps_text, links = [], [], []
    for resource, group in _groups(operations).items():
        task = f"{short}-{resource.replace('_', '-')}"
        tasks.append(task)
        steps = []
        for operation in group:
            params = [p.name for p in operation.params if p.required]
            refusal = ', refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)' if any(p.place == "path" for p in operation.params) else ""
            steps.append(f'            ToolStep("{prefix}_{operation.name}", params={_tuple(params) if params else "()"}, result=("id",){refusal}),')
        steps_text.append(f'    ToolUseContract(\n        "{task}",\n        (\n' + "\n".join(steps) + "\n        ),\n    ),")
        tools = [f"{prefix}_{o.name}" for o in group]
        links.append(
            f'    SurfaceLink(\n        "{task}",\n        tools={_tuple(tools)},\n'
            f'        prompts=("{short}-operator", "{short}-steward"),\n        skills=("{short}-operations",),\n    ),'
        )
    locations = [
        f'DataLocation("{sid}", ("{n["Class"]}Item",), "{n["upper"]}_BASE_URL", "{tool}", federation_key="id")' for sid, tool in located
    ]
    location_text = "(" + ", ".join(locations) + ("," if len(locations) == 1 else "") + ")" if locations else "()"
    return (
        f'"""What the {n["Display"]} surface declares: tool use, links, data locations and roles.\n\n'
        'The SDK serves these as the `ontology://` contracts resource and answers "how\n'
        'do I do task X" from them. Every tool is called by a step and named by a link.\n'
        '"""\n\n'
        "from scion_sdk.surface_contracts import BusinessRole, DataLocation, Refusal, SurfaceLink, ToolStep, ToolUseContract\n\n"
        "CONTRACTS = (\n" + "\n".join(steps_text) + "\n)\n"
        "LINKS = (\n" + "\n".join(links) + "\n)\n"
        f"LOCATIONS = {location_text}\n"
        f'ROLES = (BusinessRole("steward", tasks={_tuple(tasks)}),)\n'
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
