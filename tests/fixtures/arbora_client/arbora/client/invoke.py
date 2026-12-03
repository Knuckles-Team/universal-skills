"""Same contract as ``arbora.client.invoke``: one entrypoint, digest-checked responses."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Protocol

REGISTRY_DIGEST = "fixture-registry-digest"


class Transport(Protocol):
    async def invoke(
        self, op_id: str, params: Mapping[str, Any]
    ) -> Mapping[str, Any]: ...


async def invoke(
    transport: Transport, op_id: str, params: Mapping[str, Any]
) -> Mapping[str, Any]:
    response = await transport.invoke(op_id, params)
    meta = response.get("meta")
    if not isinstance(meta, Mapping) or meta.get("registry_digest") != REGISTRY_DIGEST:
        raise RuntimeError("Arbora registry digest mismatch")
    return response
