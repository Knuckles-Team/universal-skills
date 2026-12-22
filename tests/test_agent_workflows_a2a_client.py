"""The A2A client script against a served agent (US-AGENT-WORKFLOWS-R003)."""

from __future__ import annotations

import http.server
import json
import subprocess
import sys
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

pytestmark = pytest.mark.spec("US-AGENT-WORKFLOWS-R003")

SCRIPT = (
    Path(__file__).resolve().parent.parent
    / "universal_skills/skills/agent-workflows/scripts/a2a_client.py"
)
ARTIFACT = {"artifacts": [{"parts": [{"kind": "text", "text": "the reply"}]}]}
HISTORY = {
    "history": [{"role": "agent", "parts": [{"kind": "text", "text": "the reply"}]}]
}


class _Agent(http.server.BaseHTTPRequestHandler):
    """Refuses a send that waits or has no key; the task ends at the second poll."""

    reply: dict[str, Any] = {}
    ends = True
    polls = 0

    def do_GET(self) -> None:
        self._send(200, {"name": "agent"})

    def do_POST(self) -> None:
        call = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if call["method"] == "tasks/get":
            type(self).polls += 1
            done = self.ends and self.polls >= 2
            task = {"id": "t1", "status": {"state": "completed" if done else "working"}}
            return self._send(200, {"result": {**task, **(self.reply if done else {})}})
        params = call["params"]
        if params.get("configuration") != {"blocking": False}:
            return self._send(501, {"error": {"code": -32004}})
        if self.headers["Idempotency-Key"] != params["message"]["messageId"]:
            return self._send(400, {"error": {"code": -32602}})
        self._send(200, {"result": {"id": "t1", "status": {"state": "submitted"}}})

    def _send(self, status: int, body: dict[str, Any]) -> None:
        raw = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *_args: Any) -> None:
        return None


@pytest.fixture
def agent() -> Iterator[tuple[type[_Agent], str]]:
    handler = type("Agent", (_Agent,), {})
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield handler, f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    server.server_close()


def _chat(url: str, *extra: str) -> subprocess.CompletedProcess[str]:
    command = [sys.executable, str(SCRIPT), "--url", url, "--query", "hi", *extra]
    return subprocess.run(
        command, capture_output=True, text=True, timeout=50, check=False
    )


@pytest.mark.parametrize("reply", [ARTIFACT, HISTORY], ids=["artifact", "history"])
def test_chat_polls_until_the_task_ends_and_prints_the_reply(
    agent: tuple[type[_Agent], str], reply: dict[str, Any]
) -> None:
    handler, url = agent
    handler.reply = reply
    done = _chat(url)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "the reply" in done.stdout
    assert handler.polls == 2


def test_chat_stops_at_the_limit_and_fails(agent: tuple[type[_Agent], str]) -> None:
    handler, url = agent
    handler.ends = False
    done = _chat(url, "--max-wait", "3")
    assert done.returncode == 1
    assert "No result after 3 seconds" in done.stdout
