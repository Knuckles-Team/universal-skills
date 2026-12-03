"""US-WEB-RESEARCH-R001.5: the skill reaches research.web and nothing else."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from arbora_fixture import CLIENT_DOUBLE, TOKEN, FixtureArbora

CRAWL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "web-crawler"
    / "scripts"
    / "crawl.py"
)

# Runs crawl.py as a program and denies every network destination except the fixture.
GUARD = """
import runpy, socket, sys
allowed = {sys.argv[1]}
real_connect = socket.socket.connect
def guarded(self, address):
    host = address[0] if isinstance(address, tuple) else address
    if host not in allowed:
        raise OSError("egress denied: " + str(host))
    return real_connect(self, address)
socket.socket.connect = guarded
real_resolve = socket.getaddrinfo
def resolve(host, *args, **kwargs):
    if host not in allowed:
        raise OSError("egress denied: " + str(host))
    return real_resolve(host, *args, **kwargs)
socket.getaddrinfo = resolve
sys.argv = [sys.argv[2]] + sys.argv[3:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""


@pytest.mark.spec("US-WEB-RESEARCH-R001.5")
def test_skill_reaches_research_web_only(tmp_path: Path) -> None:
    """One subprocess run: the fixture sees one research.web call and no other request."""
    documents = [{"document_id": "web:1", "url": "https://a.example/", "citations": []}]
    handlers = {"research.web": lambda params: {"value": {"documents": documents}}}
    with FixtureArbora(handlers) as arbora:
        env = {k: v for k, v in os.environ.items() if not k.startswith("ARBORA_")}
        env.update(
            ARBORA_URL=arbora.url,
            ARBORA_TOKEN=TOKEN,
            PYTHONPATH=str(CLIENT_DOUBLE),
            HTTP_PROXY="",
            HTTPS_PROXY="",
        )
        result = subprocess.run(
            [sys.executable, "-c", GUARD, "127.0.0.1", str(CRAWL), "--urls", "https://a.example/"],
            capture_output=True,
            text=True,
            env=env,
            check=False,
            timeout=60,
        )
    assert result.returncode == 0, result.stderr
    assert "web:1\thttps://a.example/" in result.stdout
    assert arbora.ops == ["research.web"]
    assert arbora.calls[0][1] == {"urls": ["https://a.example/"]}
