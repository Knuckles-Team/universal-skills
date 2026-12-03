"""Spec row delivery skill verification (US-CONTENT-R004.1–R004.3)."""

from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "universal_skills" / "skills" / "spec-row-delivery" / "SKILL.md"
yaml = pytest.importorskip("yaml")


def _frontmatter(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    _, head, body = text.split("---", 2)
    return yaml.safe_load(head), body


def _body() -> str:
    return _frontmatter(SKILL)[1]


def _served_resources() -> set[str]:
    import asyncio

    from fastmcp import Client
    from scion_sdk.connector import build_server

    server = build_server("universal_skills", command_args=["--transport", "stdio"])[1]

    async def listed() -> set[str]:
        async with Client(server) as client:
            return {str(resource.uri) for resource in await client.list_resources()}

    return asyncio.run(listed())


def _version() -> str:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    return project["version"]


# -- R004.1: Content -- the delivery procedure --


@pytest.mark.spec("US-CONTENT-R004.1")
def test_skill_states_the_full_delivery_procedure() -> None:
    """Steps must appear in the order prescribed by R004.1 within the Steps section."""
    body = _body()

    # Find the Steps section
    steps_match = re.search(r"## Steps\n(.*?)(?=## )", body, re.S)
    assert steps_match, "No Steps section found"
    steps_text = steps_match.group(1)

    # Extract numbered steps
    step_lines = re.findall(r"^\s*(\d+)\.\s+(.*)", steps_text, re.M)
    assert [int(number) for number, _ in step_lines] == list(range(1, len(step_lines) + 1))
    assert len(step_lines) >= 7, f"Expected >= 7 steps, found {len(step_lines)}"

    # All six report states are named by the step that ends the run, in the order the row gives them.
    report_states = ["progress", "waiting", "ready", "blocked", "failed", "dropped"]
    whole_steps = [" ".join(chunk.split()) for chunk in re.split(r"(?m)^\s*\d+\.\s+", steps_text)[1:]]
    report_step = next(text for text in whole_steps if text.startswith("End with one report state"))
    state_positions = [report_step.find(f"`{state}`") for state in report_states]
    assert all(pos >= 0 for pos in state_positions), f"report states missing from the report step: {state_positions}"
    assert state_positions == sorted(state_positions), "report states are not in the order of the row"

    # Verify order of key operations within the Steps section
    # Step 1: read row/plan/contracts
    # Step 2: search existing code
    # Step 3: implement with bound test
    # Step 4: commit with Spec: trailer
    # Step 5: run gates
    # Step 6: report state
    # Step 7: resolve review thread
    # Step 8: decline with reason
    # Step 9: stop on stop_addressing

    # Find positions of key phrases within the Steps section
    positions: dict[str, int] = {}
    for phrase, key in [
        ("read the row", "read"),
        ("search the existing code", "search"),
        ("implement the row", "implement"),
        ("Commit the change with", "commit"),
        ("run the gates", "gates"),
        ("report state", "report_state"),
        ("resolve a review thread", "resolve"),
        ("declined", "decline"),
        ("stop_addressing", "stop"),
    ]:
        pos = steps_text.lower().find(phrase.lower())
        assert pos >= 0, f"Missing key phrase '{phrase}' in Steps section"
        positions[key] = pos

    # Verify ascending order
    keys_in_order = ["read", "search", "implement", "commit", "gates",
                     "report_state", "resolve", "decline", "stop"]
    prev_pos = -1
    for key in keys_in_order:
        pos = positions[key]
        assert pos > prev_pos, f"'{key}' not after previous step in order"
        prev_pos = pos

    # Forbidden actions section must contain all four prohibitions
    forbidden = re.search(r"## Forbidden actions\n(.*?)(?=## )", body, re.S)
    assert forbidden, "No Forbidden actions section"
    forbidden_text = forbidden.group(1).lower()
    assert "never merge" in forbidden_text, "Missing 'never merge'"
    assert "auto-merge" in forbidden_text, "Missing 'auto-merge arming'"
    assert "spec edit" in forbidden_text or "spec.md" in body.lower(), \
        "Missing 'spec edit'"
    assert "--skip" in body.lower() or "skipped gate" in forbidden_text, \
        "Missing 'skipped gate'"


# -- R004.2: Frontmatter and catalog registration --


@pytest.mark.spec("US-CONTENT-R004.2")
def test_frontmatter_is_portable_and_the_catalog_lists_the_skill() -> None:
    """Frontmatter must be portable and the catalog must list this skill."""
    meta, body = _frontmatter(SKILL)

    assert meta["name"] == "spec-row-delivery"
    assert isinstance(meta["description"], str) and len(meta["description"]) <= 1024
    assert meta["metadata"]["domain"] == "development"
    assert meta["metadata"]["skill_type"] == "skill"
    assert meta["metadata"]["version"] == _version()

    # Check portable keys (only allowed top-level keys)
    allowed_keys = {"name", "description", "license", "metadata",
                    "allowed-tools", "compatibility"}
    assert set(meta) <= allowed_keys, f"Unexpected top-level keys: {set(meta) - allowed_keys}"

    # Verify the skill passes frontmatter portability: name matches folder
    assert re.fullmatch(r"[a-z0-9-]{1,64}", meta["name"])
    assert SKILL.parent.name == meta["name"]

    # The catalog the SDK serves lists the skill as a resource.
    assert "skill://spec-row-delivery/SKILL.md" in _served_resources()


# -- R004.3: Neutral text, prohibitions --


@pytest.mark.spec("US-CONTENT-R004.3")
def test_skill_text_is_neutral_and_forbids_merge_and_skips() -> None:
    """The text must forbid merge, arming, spec edit, skipped gates and
    contain no host, private domain or local path."""
    body = _body()

    # Four prohibitions, each read from the section that forbids actions
    forbidden = re.search(r"## Forbidden actions\n(.*?)(?=\n## )", body, re.S)
    assert forbidden, "No Forbidden actions section"
    section = " ".join(forbidden.group(1).lower().split())
    assert "never merge the change" in section, "Missing 'merge' prohibition"
    assert "never configure the repository or pull request to auto-merge" in section, "Missing 'auto-merge' prohibition"
    assert "never edit the tracked" in section and "spec.md" in section, "Missing 'spec edit' prohibition"
    assert "never run a gate with" in section and "required check" in section, "Missing 'skipped gate' prohibition"

    # No private domains or local paths
    forbidden_patterns = [
        r"\.arpa\b", r"\.lan\b", r"\.internal\b",
        r"/home/", r"/Users/", r"/var/tmp",
        r"https?://",
    ]
    for pat in forbidden_patterns:
        match = re.search(pat, body)
        assert not match, f"Found forbidden pattern '{pat}' at position {match.start()}"
