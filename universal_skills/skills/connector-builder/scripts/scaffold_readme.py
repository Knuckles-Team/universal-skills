"""The README of a generated connector, in the fleet structure (US-CONNECTOR-BUILDER-R017.4).

Sections, in order: title, badges, one-line quote, Overview, Tools, Data sources,
Installation, Configuration, Specifications, Development, License. The Tools table
reads the generated `Api` methods through the SDK's own condensed grouping, so the
README names exactly the tools the SDK serves, and the Data sources table the
generated source declarations.
"""

from __future__ import annotations

import ast
import re

from api_surface import Operation
from condensed_tools import served_tools

#: The setting rows every variant of an API connector carries: (suffix, kind, meaning).
API_SETTINGS = (
    ("BASE_URL", "Endpoint", "The {Display} API base URL."),
    ("TOKEN", "Credential (server-side only)", "The bearer token the SDK sends; replace the scheme in `{pkg}/auth.py` to match the provider."),
)
WRAP_SETTINGS = (
    ("UPSTREAM_URL", "Endpoint", "The provider MCP server the connector wraps; unset declares no upstream."),
    ("TOKEN", "Credential (server-side only)", "The credential the SDK resolves per upstream call."),
    ("ALLOWED_SCOPES", "Policy", "Comma-separated scopes a call may name; a call outside the list is refused."),
    ("UPSTREAM_FINGERPRINT", "Policy", "The expected tool-list fingerprint; a different one refuses the upstream."),
    ("TLS_PROFILE", "Policy", "A TLS profile from the SDK catalog; unset uses the system trust store."),
)
PROXY_SETTINGS = (
    ("UPSTREAM_PROXY", "Switch", "Serve the provider's own MCP server beside the API tools; off by default."),
    ("UPSTREAM_URL", "Endpoint", "The provider MCP server to serve while the switch is on."),
    ("UPSTREAM_FINGERPRINT", "Policy", "The expected tool-list fingerprint; a different one refuses the upstream."),
    ("TLS_PROFILE", "Policy", "A TLS profile from the SDK catalog; unset uses the system trust store."),
)
WRAP_TOOLS = (
    ("{prefix}_<tool>", "Every tool of the provider MCP server, mounted with the provider's typed input schema behind the governance middleware."),
    ("connector_refusal_codes", "List the typed refusal codes the governance returns."),
    ("registry_list_namespaces", "List the mounted upstream namespaces."),
    ("registry_status", "Read the state of one upstream namespace."),
    ("registry_activate", "Activate one upstream namespace; asks for approval."),
    ("registry_deactivate", "Deactivate one upstream namespace; asks for approval."),
)
SOURCE_RE = re.compile(r'source_meta\(\s*tool="(?P<tool>[^"]+)",\s*source_id="(?P<id>[^"]+)",\s*record_type="(?P<type>[^"]+)"')


def _cell(text: str) -> str:
    return " ".join(text.split()).replace("|", "\\|")


_VERB_PATH = re.compile(r"^\s*(GET|HEAD|POST|PUT|PATCH|DELETE)\s+(/\S*)\s*$")


def _operations(api_source: str) -> list[Operation]:
    """The operations of the generated `Api` class, from each method's docstring."""
    tree = ast.parse(api_source)
    operations = []
    for node in tree.body:
        if not isinstance(node, ast.ClassDef) or node.name != "Api":
            continue
        for item in node.body:
            if not isinstance(item, ast.FunctionDef) or item.name.startswith("_"):
                continue
            doc = ast.get_docstring(item) or ""
            lines = doc.splitlines()
            summary = lines[0].strip().rstrip(".") if lines else item.name.replace("_", " ")
            for line in lines:
                match = _VERB_PATH.match(line)
                if match:
                    operations.append(Operation(item.name, match.group(1), match.group(2), summary, ()))
                    break
    return operations


def api_tools(api_source: str, prefix: str) -> list[tuple[str, str]]:
    """(tool name, what it does) for each condensed tool the SDK serves over `Api`."""
    rows = []
    for tool in served_tools(_operations(api_source), prefix=prefix):
        serves = ", ".join(
            f"`{served.operation.operation_id}` ({served.operation.method})" for served in tool.operations
        )
        rows.append((tool.name, f"Methods {', '.join(tool.methods)}; serves {serves}."))
    return rows


def sources(source_text: str) -> list[tuple[str, str, str]]:
    """(source id, tool, record type) for each declared source."""
    return [(m["id"], m["tool"], m["type"]) for m in SOURCE_RE.finditer(source_text)]


def _table(head: tuple[str, ...], rows: list[tuple[str, ...]]) -> str:
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)


def render(n: dict[str, str], out: dict[str, str], *, wrap: bool, proxy: bool) -> str:
    """The README text for the generated tree `out`."""
    fleet, pkg, upper, prefix = n["fleet"], n["pkg"], n["upper"], n["short_snake"]
    if wrap:
        tool_rows = [(f"`{name.format(prefix=prefix)}`", _cell(text)) for name, text in WRAP_TOOLS]
        tools_intro = (
            f"The SDK mounts the provider MCP server under the `{prefix}` namespace, so each provider tool is served as `{prefix}_<tool>` "
            "with the provider's own schema. The governance tools below are always served."
        )
        overview = (
            f"The connector wraps the {n['Display']} MCP server behind one governance layer: typed refusal codes, write approval, "
            "a scope allow list and an audit record on every call. The SDK serves the rest over MCP: prompts, skills, "
            "ontology resources and the data-source declaration (`connector://resources`)."
        )
        settings = WRAP_SETTINGS
    else:
        tool_rows = [(f"`{name}`", _cell(text)) for name, text in api_tools(out[f"{pkg}/api_client.py"], prefix)]
        tools_intro = (
            f"The SDK serves the condensed surface: one tool per resource of `{pkg}/api_client.py`, named `<prefix>_<resource>`, "
            "with a `method` parameter. GET reads, writes go through the SDK's write mechanism, and DELETE asks for confirmation."
        )
        overview = (
            f"The connector serves the {n['Display']} API over MCP as the SDK's condensed surface. The SDK serves everything over MCP: "
            "tools, prompts, skills, ontology resources and the data-source declaration (`connector://resources`)."
        )
        settings = API_SETTINGS + (PROXY_SETTINGS if proxy else ())
    if proxy:
        tool_rows.append((f"`{prefix}up_<tool>`", f"Every tool of the provider's own MCP server, served only while `{upper}_UPSTREAM_PROXY` is on."))
        overview += " The provider's own MCP server is an optional upstream, off by default."
    declared = sources(out.get(f"{pkg}/connector_sources.py", ""))
    if declared:
        data = (
            f"Declared in `{pkg}/connector_sources.py` and served as `connector://resources`.\n\n"
            + _table(("Source", "Tool", "Record type"), [(f"`{i}`", f"`{t}`", f"`{r}`") for i, t, r in declared])
        )
    else:
        data = f"This connector declares no ingest stream yet; map a read in `{pkg}/connector_sources.py` to declare one."
    config_rows = [(f"`{upper}_{suffix}`", kind, _cell(meaning.format(Display=n["Display"], pkg=pkg))) for suffix, kind, meaning in settings]
    return f"""# {fleet}

![PyPI - Version](https://img.shields.io/pypi/v/{fleet})
![PyPI - License](https://img.shields.io/pypi/l/{fleet})
![GitHub last commit](https://img.shields.io/github/last-commit/Knuckles-Team/{fleet})

> MCP connector for {n["Display"]}.

## Overview

{overview}

## Tools

{tools_intro}

{_table(("Tool", "What it does"), tool_rows)}

## Data sources

{data}

## Installation

```bash
pip install {fleet}
{fleet} --transport stdio
```

For HTTP, `{fleet} --transport streamable-http --host 0.0.0.0 --port 8000`. The connector is also published as a container image by the shared release pipeline.

## Configuration

{_table(("Variable", "Kind", "Meaning"), config_rows)}

Transport, auth, TLS profile, retries and credential rotation are SDK components; see the scion-sdk documentation for the inherited `SCION_*` and `MCP_*` variables.

## Specifications

Every behavior is a row in `specs/{fleet}/` with a bound test (`specs/README.md` indexes the specs). Status is computed, never written. `specs/{fleet}/research.md` ends with a `Reviewer:` line that reads `pending` until a different agent has run the `spec-red-team` skill.

## Development

```bash
uv sync --all-extras
uv run pytest
uvx pre-commit run --all-files
```

`AGENTS.md` holds the contributor guidance, the spec-driven flow and the release steps (bump first, tag last).

## License

MIT. See `LICENSE`.
"""
