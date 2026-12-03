"""Same wire contract as ``arbora.client.http``: POST /api/v1/ops/<op> with a bearer token."""

from __future__ import annotations

import asyncio
import json
import urllib.error
import urllib.request
from collections.abc import Mapping
from typing import Any


class OperationError(Exception):
    """The served operation refused the call with ``code``."""

    def __init__(self, code: str, details: Mapping[str, Any] | None = None) -> None:
        self.code = code
        self.details = dict(details or {})
        super().__init__(code)


class HttpTransport:
    def __init__(self, base_url: str, token: str, *, timeout_s: float = 30.0) -> None:
        if not base_url.startswith(("http://", "https://")):
            raise ValueError("base_url must be an absolute http(s) URL")
        if not token:
            raise ValueError("a bearer token is required")
        self._base_url = base_url.rstrip("/")
        self._token = token
        self._timeout_s = timeout_s

    def _post(self, op_id: str, params: Mapping[str, Any]) -> tuple[int, bytes]:
        request = urllib.request.Request(
            f"{self._base_url}/api/v1/ops/{op_id}",
            data=json.dumps(dict(params)).encode(),
            headers={
                "Authorization": f"Bearer {self._token}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self._timeout_s) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as error:
            return error.code, error.read()

    async def invoke(self, op_id: str, params: Mapping[str, Any]) -> Mapping[str, Any]:
        status, body = await asyncio.to_thread(self._post, op_id, params)
        try:
            payload = json.loads(body)
        except ValueError as exc:
            raise OperationError("UNAVAILABLE", {"status": status}) from exc
        error = payload.get("error") if isinstance(payload, Mapping) else None
        if not isinstance(payload, Mapping) or not payload.get("ok") or error:
            details = error if isinstance(error, Mapping) else {}
            raise OperationError(str(details.get("code") or "UNAVAILABLE"), details)
        return payload
