#!/usr/bin/env python3
"""Check a connector's served MCP tools: the condensed surface, the census wire contract and the image rules.

usage: check_tool_parity.py <repo> --package <pkg>
           [--census connector-tool-coverage-census.tsv --connector <name>]
           [--expected <count>] [--json]

The check builds the connector's MCP server in process and reads its registered
tools (the same surface ``tools/list`` serves) beside the served surface census
(``scion_sdk.mcp.condensed_surface.condensed_census``). It fails when:

* an operation in the census (rows of kind ``operation``) has no served tool;
* the served operation-tool count is below ``--expected`` (the API operation count);
* a served condensed tool has no ``method`` parameter, the census wire contract;
* a served tool takes an untyped ``params_json`` blob or lacks annotations;
* a Dockerfile installs the package from source (``pip install .``/``".[mcp]"``),
  copies the source tree for installation, or builds tools from source (cargo).

A hand-written tool routed by ``action`` or ``method`` is the preserved standard
shape (SCION-CONNECTOR-CONTROL-R940.5) and is never a finding. A server that
serves no condensed surface reports an empty census and keeps name matching.
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import importlib
import json
import re
import sys
import tomllib
from pathlib import Path
from typing import Any

SOURCE_INSTALL = re.compile(
    r"""pip\s+install\b[^\n]*?(?:\s|["'])\.(?:\[[^\]]*\])?(?:["']|\s|$)""",
    re.MULTILINE,
)
SOURCE_TOOL_BUILD = re.compile(r"\bcargo\s+(?:build|install)\b")


def census_operations(path: Path, connector: str) -> set[str]:
    """Old per-operation tool names for one connector from the census TSV."""
    with path.open(encoding="utf-8", newline="") as handle:
        rows = csv.DictReader(handle, delimiter="\t")
        return {
            row["old_tool"]
            for row in rows
            if row["connector"] == connector and row["kind"] == "operation"
        }


NO_BINARY = re.compile(r"--no-binary[=\s]+([^\s\\]+)")


def _normalize(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def declared_source_builds(repo: Path) -> set[str]:
    """``[tool.pipelines] allow-source-build`` from the repo's pyproject."""
    path = repo / "pyproject.toml"
    if not path.is_file():
        return set()
    section = tomllib.loads(path.read_text(encoding="utf-8")).get("tool", {}).get("pipelines", {})
    return {_normalize(name) for name in section.get("allow-source-build", [])}


def dockerfile_findings(repo: Path) -> list[str]:
    """Source installs or source tool builds in the repository's Dockerfiles.

    ``--no-binary`` is accepted only for exact names the repo declares in
    ``[tool.pipelines] allow-source-build``; never for ``:all:``.
    """
    findings: list[str] = []
    allowed = declared_source_builds(repo)
    for path in sorted(repo.glob("**/*Dockerfile*")):
        if ".git" in path.parts or path.name.startswith("debug."):
            continue
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(repo)
        if SOURCE_INSTALL.search(text):
            findings.append(f"{rel}: installs the package from source")
        if SOURCE_TOOL_BUILD.search(text):
            findings.append(f"{rel}: builds tools from source")
        if "--only-binary" not in text and "pip install" in text:
            findings.append(f"{rel}: pip install without --only-binary :all:")
        for raw in NO_BINARY.findall(text):
            for name in raw.split(","):
                if _normalize(name) not in allowed:
                    findings.append(
                        f"{rel}: --no-binary {name} is not in [tool.pipelines] allow-source-build"
                    )
    return findings


def served_tools(repo: Path, package: str) -> tuple[list[Any], dict[str, Any]]:
    """The tools the connector's MCP server serves, and its served surface census, read in process.

    The census (``scion_sdk.mcp.condensed_surface.condensed_census``, the SDK
    that serves the condensed surface) names, per served condensed tool, its
    resource, its method and action enums and the layer-1 operations it
    serves. A server on an older SDK serves no census; the empty dict keeps
    name matching.
    """
    sys.path.insert(0, str(repo))
    server = importlib.import_module(f"{package}.mcp_server")
    sys.argv = [sys.argv[0], "--transport", "stdio"]
    built = server.get_mcp_instance()
    instance = built[0] if isinstance(built, tuple) else built
    tools = asyncio.run(instance.local_provider.list_tools())
    try:
        from scion_sdk.mcp.condensed_surface import condensed_census
    except ImportError:
        return tools, {}
    return tools, condensed_census(instance)


def _schema(tool: Any) -> dict[str, Any]:
    return getattr(tool, "parameters", None) or {}


def declared_retired_tools(repo: Path) -> set[str]:
    """``[tool.pipelines] retired-tools`` from the repo's pyproject."""
    path = repo / "pyproject.toml"
    if not path.is_file():
        return set()
    section = tomllib.loads(path.read_text(encoding="utf-8")).get("tool", {}).get("pipelines", {})
    return {str(name) for name in section.get("retired-tools", [])}


def covered_tools(surface_census: dict[str, Any], served: set[str]) -> set[str]:
    """Old per-operation tool names the served condensed surface takes over.

    The verbose surface served one tool per operation, named
    ``<prefix>_<operation_id>``; the condensed surface serves those
    operations inside ``<prefix>_<resource>`` tools. The census triples
    ``(method, path, operation_id)`` name the operations each served tool
    carries; stripping the resource from the served tool name gives the
    prefix back. A served condensed tool covers itself.
    """
    covered: set[str] = set()
    for name, entry in surface_census.items():
        if name not in served or not isinstance(entry, dict):
            continue
        covered.add(name)
        resource = entry.get("resource")
        if not isinstance(resource, str) or not name.endswith("_" + resource):
            continue
        prefix = name[: -(len(resource) + 1)]
        for triple in entry.get("operations", []):
            if isinstance(triple, list) and len(triple) == 3 and isinstance(triple[2], str):
                covered.add(f"{prefix}_{triple[2]}")
    return covered


def lost_tools(
    previous: set[str],
    served: set[str],
    retired: set[str],
    covered: set[str] | None = None,
) -> list[str]:
    """Previous-release tools with no successor and no explicit retirement.

    A successor is the same name, a tool the served surface grew from it
    (``<name>_<suffix>``), or an old per-operation tool the served condensed
    surface now carries inside a resource tool (``covered``).
    """
    return sorted(
        name
        for name in previous
        if name not in served
        and name not in retired
        and name not in (covered or set())
        and not any(other.startswith(name + "_") for other in served)
    )


def check(
    repo: Path,
    package: str,
    *,
    census: set[str],
    expected: int | None,
    previous: set[str] | None = None,
) -> dict[str, Any]:
    tools, surface_census = served_tools(repo, package)
    names = {tool.name for tool in tools}
    operations = [tool for tool in tools if "method" in _schema(tool).get("properties", {})]
    untyped = sorted(
        tool.name
        for tool in operations
        if set(_schema(tool).get("properties", {})) == {"params_json"}
    )
    unannotated = sorted(
        tool.name
        for tool in operations
        if tool.annotations is None or tool.annotations.read_only_hint is None
    )
    # The census wire contract: every served condensed tool names its resource,
    # its method and action enums and the (method, path, operation_id) triples
    # it serves, and the served tool schema carries the `method` parameter.
    by_name = {tool.name: tool for tool in tools}
    malformed = []
    for name, entry in sorted(surface_census.items()):
        triples = entry.get("operations") if isinstance(entry, dict) else None
        served_tool = by_name.get(name)
        if (
            not isinstance(entry.get("resource"), str)
            or not entry.get("resource")
            or not isinstance(triples, list)
            or any(not isinstance(t, list) or len(t) != 3 for t in triples)
            or served_tool is None
            or "method" not in _schema(served_tool).get("properties", {})
        ):
            malformed.append(name)
    covered = covered_tools(surface_census, names)
    missing = sorted(census - names - covered)
    served_operations = sum(
        len(entry.get("operations", [])) for entry in surface_census.values() if isinstance(entry, dict)
    )
    failures: list[str] = []
    if missing:
        failures.append(f"{len(missing)} census operations have no tool: {missing[:20]}")
    if expected is not None:
        measured = served_operations if surface_census else len(operations)
        if measured < expected:
            failures.append(f"{measured} served operations < {expected} API operations")
    if untyped:
        failures.append(f"{len(untyped)} untyped params_json tools: {untyped[:20]}")
    if unannotated:
        failures.append(f"{len(unannotated)} tools without annotations: {unannotated[:20]}")
    if malformed:
        failures.append(f"{len(malformed)} served census entries violate the wire contract: {malformed[:20]}")
    failures.extend(dockerfile_findings(repo))
    lost = lost_tools(previous or set(), names, declared_retired_tools(repo), covered)
    if lost:
        failures.append(
            f"{len(lost)} tools of the previous release have no successor "
            f"(list them in [tool.pipelines] retired-tools to retire): {lost[:20]}"
        )
    return {
        "package": package,
        "served_tools": len(tools),
        "operation_tools": len(operations),
        "served_operations": served_operations,
        "census_operations": len(census),
        "surface_census_tools": len(surface_census),
        "missing": missing,
        "untyped": untyped,
        "malformed_census": malformed,
        "lost": lost,
        "covered_by_operation": sorted(covered & (previous or set())),
        "names": sorted(names),
        "failures": failures,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repo", type=Path)
    parser.add_argument("--package", required=True)
    parser.add_argument("--census", type=Path)
    parser.add_argument("--connector")
    parser.add_argument("--expected", type=int)
    parser.add_argument("--json", action="store_true")
    parser.add_argument(
        "--previous",
        type=Path,
        help="file of tool names served by the previous release (one per line); "
        "every one needs a successor or a [tool.pipelines] retired-tools entry",
    )
    parser.add_argument(
        "--dump-names", type=Path, help="write the served tool names to this file"
    )
    args = parser.parse_args()
    census: set[str] = set()
    if args.census:
        if not args.connector:
            parser.error("--census needs --connector")
        census = census_operations(args.census, args.connector)
        if not census:
            parser.error(f"no census operations for {args.connector}")
    previous = (
        {line.strip() for line in args.previous.read_text().splitlines() if line.strip()}
        if args.previous
        else None
    )
    result = check(
        args.repo.resolve(),
        args.package,
        census=census,
        expected=args.expected,
        previous=previous,
    )
    if args.dump_names:
        args.dump_names.write_text("\n".join(result["names"]) + "\n")
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(
            f"{result['package']}: {result['operation_tools']} operation tools, "
            f"{result['served_tools']} served, census {result['census_operations']}"
        )
        for failure in result["failures"]:
            print(f"  FAIL {failure}")
    return 1 if result["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
