"""US-SKILL-GRAPH-BUILDER-R002.2: a web source is built from research.web Documents."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

from arbora_fixture import CLIENT_DOUBLE, TOKEN, FixtureArbora

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "skill-graph-builder"
    / "scripts"
    / "generate_skill.py"
)
PAGES = {
    "https://docs.example.org/intro": ("chunk-a", "# Introduction\n\nStart here."),
    "https://docs.example.org/usage": ("chunk-b", "# Usage\n\nCall it twice."),
}


def _handlers() -> dict:
    documents = [
        {
            "document_id": f"web:{n}",
            "url": url,
            "citations": [
                {"chunk_id": chunk, "retrieved_at": "2026-01-01T00:00:00Z", "content_digest": "d"}
            ],
        }
        for n, (url, (chunk, _)) in enumerate(PAGES.items())
    ]
    texts = {chunk: text for chunk, text in PAGES.values()}
    return {
        "research.web": lambda params: {"value": {"documents": documents}},
        "eg.graph.GetNodeProperties": lambda p: {"properties": {"text": texts[p["node_id"]]}},
    }


@pytest.mark.spec("US-SKILL-GRAPH-BUILDER-R002.2")
def test_web_source_is_built_from_research_web_documents(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The graph holds one page per cited Document and the builder makes no other request."""
    spec = importlib.util.spec_from_file_location("generate_skill_served_test", SCRIPT)
    assert spec and spec.loader
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    with FixtureArbora(_handlers()) as arbora:
        monkeypatch.setenv("ARBORA_URL", arbora.url)
        monkeypatch.setenv("ARBORA_TOKEN", TOKEN)
        monkeypatch.setenv("PYTHONPATH", str(CLIENT_DOUBLE))
        result = builder.generate_skill(
            "https://docs.example.org/", "example", output_dir=str(tmp_path), max_pages=2
        )
    graph = Path(result["skill_dir"])
    assert arbora.ops == ["research.web", "eg.graph.GetNodeProperties", "eg.graph.GetNodeProperties"]
    assert arbora.calls[0][1] == {"urls": ["https://docs.example.org/"], "max_pages": 2}
    assert result["file_count"] == 2
    bodies = sorted(p.read_text(encoding="utf-8") for p in (graph / "reference").glob("*.md"))
    assert bodies == sorted(text + "\n" for _, text in PAGES.values())
    manifest = json.loads((graph / "sources.json").read_text(encoding="utf-8"))
    assert [s["kind"] for s in manifest["sources"]] == ["web"]
    assert manifest["sources"][0]["doc_count"] == 2
    assert result["validation_errors"] == []
