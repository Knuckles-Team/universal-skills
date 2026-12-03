"""US-WEB-RESEARCH: web-crawler is a thin client of the served research.web operation."""

from __future__ import annotations

import ast
import hashlib
import importlib.util
import sys
from pathlib import Path

import pytest

from arbora_fixture import CLIENT_DOUBLE, TOKEN, FixtureArbora, Refuse

SKILLS = Path(__file__).resolve().parents[1] / "universal_skills" / "skills"
CRAWL = SKILLS / "web-crawler" / "scripts" / "crawl.py"
FETCH = SKILLS / "web-fetch" / "scripts" / "fetch.py"
FORBIDDEN_IMPORTS = {
    "httpx", "requests", "aiohttp", "urllib3", "urllib.request", "http.client",
    "crawl4ai", "playwright", "selenium", "bs4", "lxml", "html.parser", "markdownify",
}  # fmt: skip

DOCUMENT = {
    "document_id": "web:abc",
    "url": "https://docs.example.org/guide/",
    "citations": [
        {"chunk_id": "chunk-1", "retrieved_at": "2026-01-01T00:00:00Z", "content_digest": "d1"},
        {"chunk_id": "chunk-2", "retrieved_at": "2026-01-01T00:00:00Z", "content_digest": "d2"},
    ],
}


def _handlers() -> dict:
    texts = {"chunk-1": "first chunk", "chunk-2": "second chunk"}
    return {
        "research.web": lambda params: {"value": {"documents": [DOCUMENT], "state": "complete"}},
        "eg.graph.GetNodeProperties": lambda p: {"properties": {"text": texts[p["node_id"]]}},
    }


@pytest.fixture()
def arbora_client(monkeypatch: pytest.MonkeyPatch):
    """Make ``arbora.client`` importable from the stand-in and drop it afterwards."""
    monkeypatch.syspath_prepend(str(CLIENT_DOUBLE))
    for name in [n for n in sys.modules if n == "arbora" or n.startswith("arbora.")]:
        monkeypatch.delitem(sys.modules, name)
    yield
    for name in [n for n in sys.modules if n == "arbora" or n.startswith("arbora.")]:
        sys.modules.pop(name, None)


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _env(monkeypatch: pytest.MonkeyPatch, url: str) -> None:
    monkeypatch.setenv("ARBORA_URL", url)
    monkeypatch.setenv("ARBORA_TOKEN", TOKEN)


@pytest.mark.spec("US-WEB-RESEARCH-R001.1")
@pytest.mark.usefixtures("arbora_client")
def test_crawl_calls_research_web(monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    """One run sends one research.web call with the mapped arguments and prints the citations."""
    crawl = _load(CRAWL, "crawl_under_test")
    with FixtureArbora(_handlers()) as arbora:
        _env(monkeypatch, arbora.url)
        code = crawl.main(
            ["--query", "vector index", "--urls", "https://a.example/x, https://b.example/y",
             "--backend", "archivebox", "--max-pages", "3"]
        )  # fmt: skip
    assert code == 0
    assert arbora.ops == ["research.web"]
    (_, params, auth) = arbora.calls[0]
    assert params == {
        "query": "vector index",
        "urls": ["https://a.example/x", "https://b.example/y"],
        "backend": "archivebox",
        "max_pages": 3,
    }
    assert auth == f"Bearer {TOKEN}"
    out = capsys.readouterr().out
    assert "web:abc\thttps://docs.example.org/guide/" in out
    assert "cite chunk-1 2026-01-01T00:00:00Z d1" in out


@pytest.mark.spec("US-WEB-RESEARCH-R001.2")
def test_skill_has_no_http_client() -> None:
    """The skill scripts import no HTTP client, browser driver or HTML parser."""
    assert not (SKILLS / "web-crawler" / "scripts" / "security_runtime.py").exists()
    scripts = [*(SKILLS / "web-crawler").rglob("*.py"), *(SKILLS / "web-fetch").rglob("*.py")]
    assert CRAWL in scripts
    for script in scripts:
        for node in ast.walk(ast.parse(script.read_text(encoding="utf-8"))):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            for name in names:
                assert name not in FORBIDDEN_IMPORTS, f"{script.name} imports {name}"
                assert name.split(".")[0] not in FORBIDDEN_IMPORTS, f"{script.name} imports {name}"
    skill = (SKILLS / "web-crawler" / "SKILL.md").read_text(encoding="utf-8")
    assert "research.web" in skill
    assert "crawl4ai" not in skill
    assert len(CRAWL.read_text(encoding="utf-8").splitlines()) < 150


@pytest.mark.spec("US-WEB-RESEARCH-R001.3")
@pytest.mark.usefixtures("arbora_client")
def test_web_fetch_forwards(monkeypatch: pytest.MonkeyPatch) -> None:
    """A web-fetch run sends one research.web call with one URL and max_pages 1."""
    fetch = _load(FETCH, "fetch_under_test")
    with FixtureArbora(_handlers()) as arbora:
        _env(monkeypatch, arbora.url)
        monkeypatch.setattr(sys, "argv", ["fetch.py", "--url", "https://example.org/page"])
        assert fetch.main() == 0
    assert arbora.ops == ["research.web"]
    assert arbora.calls[0][1] == {"urls": ["https://example.org/page"], "max_pages": 1}
    source = FETCH.read_text(encoding="utf-8")
    assert "_crawler_runtime" not in source
    assert "SafeHttpCrawler" not in source


@pytest.mark.spec("US-WEB-RESEARCH-R001.4")
@pytest.mark.usefixtures("arbora_client")
def test_refusal_exits_without_fallback(
    monkeypatch: pytest.MonkeyPatch, capsys, tmp_path: Path
) -> None:
    """A refused call prints the code, exits 2 and makes no other call."""
    crawl = _load(CRAWL, "crawl_refusal")
    handlers = {"research.web": lambda params: Refuse("ROBOTS_DISALLOWED")}
    with FixtureArbora(handlers) as arbora:
        _env(monkeypatch, arbora.url)
        code = crawl.main(["--urls", "https://a.example/x", "--output-dir", str(tmp_path / "out")])
    assert code == 2
    assert "refused: ROBOTS_DISALLOWED" in capsys.readouterr().err
    assert arbora.ops == ["research.web"]
    assert not (tmp_path / "out").exists()


@pytest.mark.spec("US-WEB-RESEARCH-R001.1")
@pytest.mark.usefixtures("arbora_client")
def test_crawl_writes_one_file_per_cited_page(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The output directory holds one file per page, named by the URL digest, with chunk text."""
    crawl = _load(CRAWL, "crawl_output")
    with FixtureArbora(_handlers()) as arbora:
        _env(monkeypatch, arbora.url)
        assert crawl.main(["--urls", DOCUMENT["url"], "--output-dir", str(tmp_path)]) == 0
    name = hashlib.sha256(DOCUMENT["url"].encode()).hexdigest()[:8]
    assert [p.name for p in tmp_path.iterdir()] == [f"{name}.md"]
    assert (tmp_path / f"{name}.md").read_text(encoding="utf-8") == "first chunk\n\nsecond chunk"
    assert arbora.ops == ["research.web", "eg.graph.GetNodeProperties", "eg.graph.GetNodeProperties"]


def test_crawl_requires_a_target_and_an_endpoint(monkeypatch: pytest.MonkeyPatch) -> None:
    """No target or no endpoint is a usage error, not a network call."""
    crawl = _load(CRAWL, "crawl_usage")
    monkeypatch.delenv("ARBORA_URL", raising=False)
    monkeypatch.delenv("ARBORA_TOKEN", raising=False)
    with pytest.raises(SystemExit) as no_target:
        crawl.main([])
    assert no_target.value.code == 2
    with pytest.raises(SystemExit) as no_endpoint:
        crawl.main(["--query", "q"])
    assert no_endpoint.value.code == 2
