"""A loopback stand-in for the arbora operation gateway, for served skill tests.

The set of operation ids and the request schemas come from ``fixtures/arbora_ops.json``, a
snapshot of the real registry: an op the real door does not register is refused as unknown,
and a request that breaks the real params schema is refused as an invalid argument, so the
fixture cannot accept what the real door would refuse.

The server speaks the gateway wire contract (POST /api/v1/ops/<op>, bearer token,
``ok``/``error``/``meta.registry_digest`` envelope) and records every call. The Python
client the skills import is replaced by ``tests/fixtures/arbora_client``, which keeps
the public surface of ``arbora.client`` and talks to this server over a real socket.
"""

from __future__ import annotations

import json
import secrets
import threading
from collections.abc import Callable, Mapping
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import jsonschema

OPS_SNAPSHOT = json.loads(
    (Path(__file__).resolve().parent / "fixtures" / "arbora_ops.json").read_text(encoding="utf-8")
)
REGISTRY_DIGEST = OPS_SNAPSHOT["registry_digest"]
TOKEN = secrets.token_hex(16)
CLIENT_DOUBLE = Path(__file__).resolve().parent / "fixtures" / "arbora_client"

Handler = Callable[[dict[str, Any]], Any]


class Refuse:
    """Return this from a handler to refuse the call with an operation code."""

    def __init__(self, code: str) -> None:
        self.code = code


class FixtureArbora:
    """Serve registered handlers on 127.0.0.1 and record each call as (op, params, auth)."""

    def __init__(self, handlers: Mapping[str, Handler]) -> None:
        self.handlers = dict(handlers)
        self.calls: list[tuple[str, dict[str, Any], str]] = []
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), self._handler_class())
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self._server.server_address[1]}"

    @property
    def ops(self) -> list[str]:
        return [op for op, _, _ in self.calls]

    def __enter__(self) -> FixtureArbora:
        self._thread.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5)

    def answer(self, op: str, params: dict[str, Any]) -> Any:
        """Refuse what the real registry refuses; otherwise run the registered handler."""
        if op not in OPS_SNAPSHOT["ops"]:
            return Refuse("UNKNOWN_OPERATION")
        schema = OPS_SNAPSHOT["params"].get(op)
        if schema is not None and next(iter(jsonschema.Draft202012Validator(schema).iter_errors(params)), None):
            return Refuse("INVALID_ARGUMENT")
        handler = self.handlers.get(op)
        return handler(params) if handler else Refuse("UNAVAILABLE")

    def _handler_class(self) -> type[BaseHTTPRequestHandler]:
        owner = self

        class _Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length") or 0)
                params = json.loads(self.rfile.read(length) or b"{}")
                op = self.path.rsplit("/", 1)[-1]
                owner.calls.append((op, params, self.headers.get("Authorization", "")))
                answer = owner.answer(op, params)
                meta = {"registry_digest": REGISTRY_DIGEST}
                if isinstance(answer, Refuse):
                    status, body = 403, {"ok": False, "error": {"code": answer.code}}
                else:
                    status, body = 200, {"ok": True, "result": answer}
                payload = json.dumps({**body, "meta": meta}).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, *args: object) -> None:
                return

        return _Handler
