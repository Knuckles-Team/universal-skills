"""The A2A client script against a served agent (US-AGENT-WORKFLOWS-R003)."""

from __future__ import annotations

import http.server
import json
import os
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
    tokens: frozenset[str] = frozenset()
    seen: list[str]
    streamed = 0

    def _signed_in(self) -> bool:
        """Refuse a request without an accepted token, when the agent wants one."""
        given = self.headers["Authorization"] or ""
        self.seen.append(given)
        if not self.tokens or given.removeprefix("Bearer ") in self.tokens:
            return True
        self._send(401, {"error": {"code": -32000}})
        return False

    def do_GET(self) -> None:
        if self._signed_in():
            self._send(200, {"name": "agent"})

    def do_POST(self) -> None:
        call = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if not self._signed_in():
            return None
        if call["method"] == "tasks/resubscribe":
            type(self).streamed += 1
            return self._events()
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

    def _events(self) -> None:
        events = [
            {"kind": "artifact-update"},
            {"kind": "status-update", "final": True},
        ]
        raw = "".join(f"data: {json.dumps({'result': e})}\n\n" for e in events).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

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
    handler = type("Agent", (_Agent,), {"seen": []})
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield handler, f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    server.server_close()


def _chat(url: str, *extra: str, **env: str) -> subprocess.CompletedProcess[str]:
    command = [sys.executable, str(SCRIPT), "--url", url, "--query", "hi", *extra]
    return subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=50,
        check=False,
        env={k: v for k, v in os.environ.items() if not k.startswith("A2A_")} | env,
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


def test_chat_signs_in_with_the_token_of_the_environment(
    agent: tuple[type[_Agent], str],
) -> None:
    handler, url = agent
    handler.reply, handler.tokens = ARTIFACT, frozenset({"token-one"})
    assert _chat(url).returncode == 1
    done = _chat(url, A2A_BEARER_TOKEN="token-one")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "the reply" in done.stdout
    assert "token-one" not in done.stdout + done.stderr


def test_a_token_file_that_changes_during_the_task_is_read_again(
    agent: tuple[type[_Agent], str], tmp_path: Path
) -> None:
    handler, _url = agent
    path = tmp_path / "token"
    path.write_text("token-one\n")

    class Renewing(handler):  # type: ignore[misc, valid-type]
        def _signed_in(self) -> bool:
            accepted = super()._signed_in()
            path.write_text("token-two\n")
            type(self).tokens = frozenset({"token-two"})
            return accepted

    Renewing.reply, Renewing.tokens = ARTIFACT, frozenset({"token-one"})
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Renewing)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        done = _chat(
            f"http://127.0.0.1:{server.server_port}", A2A_BEARER_TOKEN_FILE=str(path)
        )
    finally:
        server.shutdown()
        server.server_close()
    assert done.returncode == 0, done.stdout + done.stderr
    assert handler.seen[0] == "Bearer token-one"
    assert set(handler.seen[1:]) == {"Bearer token-two"}


@pytest.mark.parametrize(
    ("url", "extra", "env"),
    [
        ("http://agent.example.test", (), {"A2A_BEARER_TOKEN": "token-one"}),
        (
            "https://agent.example.test",
            ("--insecure",),
            {"A2A_BEARER_TOKEN": "token-one"},
        ),
        ("https://agent.example.test", (), {"A2A_BEARER_TOKEN": "token one"}),
        ("https://agent.example.test", (), {"A2A_BEARER_TOKEN_FILE": "/absent"}),
        (
            "https://agent.example.test",
            (),
            {"A2A_BEARER_TOKEN": "token-one", "A2A_BEARER_TOKEN_FILE": "/absent"},
        ),
    ],
    ids=["plain-http", "insecure", "malformed", "no-file", "both"],
)
def test_a_token_that_would_leak_or_cannot_be_used_sends_nothing(
    url: str, extra: tuple[str, ...], env: dict[str, str]
) -> None:
    done = _chat(url, *extra, **env)
    assert done.returncode == 1
    assert "Error: " in done.stdout and "Agent validation" not in done.stdout
    assert "token-one" not in done.stdout + done.stderr


def test_stream_follows_the_task_with_the_standard_method(
    agent: tuple[type[_Agent], str],
) -> None:
    handler, url = agent
    handler.reply = ARTIFACT
    done = _chat(url, "--stream")
    assert done.returncode == 0, done.stdout + done.stderr
    assert handler.streamed == 1 and "the reply" in done.stdout
    assert "Event: status-update" in done.stdout
