"""The served condensed tool names of the generated client (the one grouping).

The generated content — the README tools table, the tool-use contracts, the
operations skill, the prompts and the generated spec rows — names the tools
the SDK will serve. Those names come from the SDK's own deterministic
grouping (:func:`scion_sdk.mcp.condensed_surface.group_operations`), never
from a second copy of the algorithm in the scaffold: the same client gives
the same served tool names at generation time and at serve time.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the api_surface helper module

from api_surface import SurfaceError

if TYPE_CHECKING:
    from collections.abc import Sequence

    from scion_sdk.mcp.condensed_surface import CondensedTool

    from api_surface import Operation


def _condensed_surface() -> Any:
    """The SDK's condensed surface module, or the refusal that names it."""
    try:
        from scion_sdk.mcp import condensed_surface
    except ImportError:
        raise SurfaceError(
            "CONDENSED_SDK_MISSING",
            "the generated content names the served tools through the SDK's "
            "group_operations; install a scion-sdk that serves "
            "scion_sdk.mcp.condensed_surface",
        ) from None
    return condensed_surface


def sdk_operations(operations: Sequence[Operation]) -> list[Any]:
    """The connector's operations as SDK operations: method name, verb and path."""
    condensed = _condensed_surface()
    return [
        condensed.Operation(
            operation_id=operation.name,
            method=operation.method,
            path=operation.path,
            summary=operation.summary,
        )
        for operation in operations
    ]


def served_tools(operations: Sequence[Operation], *, prefix: str) -> list[CondensedTool]:
    """The condensed tools the SDK serves for `operations` under `prefix`."""
    return _condensed_surface().group_operations(sdk_operations(operations), prefix=prefix)


def manifest_entries(operations: Sequence[Operation]) -> list[dict[str, Any]]:
    """The declaration entries the generated `__init__.py` bakes: one per operation.

    Each entry names the client method, the verb it sends and the raw source
    path — the declaration the SDK reads at serve time instead of the
    docstring. A write whose name carries the merge token also carries the
    owner-approval flag the condensed surface requires; the flag rule is the
    SDK's own (:func:`scion_sdk.mcp.condensed_surface.needs_owner_approval`),
    never a second copy in the scaffold.
    """
    condensed = _condensed_surface()
    entries: list[dict[str, Any]] = []
    for operation in operations:
        entry: dict[str, Any] = {
            "method": operation.name,
            "http": operation.method,
            "path": operation.path,
        }
        if condensed.needs_owner_approval(operation.name):
            entry["owner_approval_required"] = True
        entries.append(entry)
    return entries
