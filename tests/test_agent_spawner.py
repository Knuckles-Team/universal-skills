"""US-AGENT-SPAWNER: isolated delegated agent spawner."""

from __future__ import annotations

import asyncio
import importlib.util
import subprocess
import sys
import types
from pathlib import Path

import pytest

SKILL_DIR = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "agent-spawner"
)
SKILL = SKILL_DIR / "SKILL.md"
SCRIPT = SKILL_DIR / "scripts" / "spawn_agent.py"


@pytest.fixture()
def skill_text() -> str:
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.fixture()
def spawn():
    """Load the spawn script as a module."""
    spec = importlib.util.spec_from_file_location("spawn_agent_under_test", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )


def _failure_row(skill_text: str, label: str) -> str:
    rows = [line for line in skill_text.splitlines() if line.startswith("|")]
    matches = [line for line in rows if label.lower() in line.lower()]
    assert len(matches) == 1, label
    return matches[0]


def _install_fake_runtime(monkeypatch: pytest.MonkeyPatch, calls: dict) -> None:
    """Replace the runtime packages the script imports with recording fakes."""

    class FakeModel:
        provider = "default-provider"
        id = "default-model"
        base_url = None
        api_key_ref = None

    class FakeConfig:
        default_chat_model = FakeModel()
        agent_system_prompt = "default system prompt"
        mcp_url = "http://mcp.invalid/mcp"
        mcp_config = "mcp_config.json"
        custom_skills_directory = None

    async def fake_chat(agent: object, prompt: str) -> None:
        calls["chat"] = prompt
        print("child result")

    def fake_create_agent(**kwargs: object) -> tuple[str, None]:
        calls["create"] = kwargs
        return "agent", None

    modules = {
        "meristem": types.ModuleType("meristem"),
        "meristem.agent": types.ModuleType("meristem.agent"),
        "meristem.agent.factory": types.ModuleType("meristem.agent.factory"),
        "meristem.core": types.ModuleType("meristem.core"),
        "meristem.core.config": types.ModuleType("meristem.core.config"),
        "meristem.core.chat_persistence": types.ModuleType(
            "meristem.core.chat_persistence"
        ),
        "scion_sdk.privacy": types.ModuleType("scion_sdk.privacy"),
    }
    modules["meristem.agent.factory"].create_agent = fake_create_agent  # type: ignore[attr-defined]
    modules["meristem.core.config"].AgentConfig = FakeConfig  # type: ignore[attr-defined]
    modules["meristem.core.chat_persistence"].chat = fake_chat  # type: ignore[attr-defined]
    modules["scion_sdk.privacy"].sanitize_for_persistence = lambda text: (text, [])  # type: ignore[attr-defined]
    modules["meristem.core"].config = modules["meristem.core.config"]  # type: ignore[attr-defined]
    for name, module in modules.items():
        monkeypatch.setitem(sys.modules, name, module)


@pytest.mark.spec("US-AGENT-SPAWNER-R001.1")
def test_step1_help(skill_text: str) -> None:
    """Step 1: --help prints usage with the three documented options."""
    result = _run("--help")
    assert result.returncode == 0
    for option in ("--prompt", "--provider", "--model-id"):
        assert option in result.stdout
        assert option in skill_text
    assert "python scripts/spawn_agent.py --help" in skill_text


@pytest.mark.spec("US-AGENT-SPAWNER-R001.2")
def test_step2_spawn(
    spawn, skill_text: str, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    """Step 2: a bounded prompt reaches the child, which exits 0 and prints."""
    calls: dict = {}
    _install_fake_runtime(monkeypatch, calls)
    monkeypatch.setattr(sys, "argv", ["spawn_agent.py", "--prompt", "do one thing"])
    assert asyncio.run(spawn.main()) == 0
    assert calls["chat"] == "do one thing"
    assert "child result" in capsys.readouterr().out
    assert '--prompt "<bounded task>"' in skill_text
    oversized = "x" * (64 * 1024 + 1)
    monkeypatch.setattr(sys, "argv", ["spawn_agent.py", "--prompt", oversized])
    assert asyncio.run(spawn.main()) == 2


@pytest.mark.spec("US-AGENT-SPAWNER-R001.3")
def test_step3_provider(
    spawn, skill_text: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Step 3: an explicit provider and model id reach the agent factory."""
    calls: dict = {}
    _install_fake_runtime(monkeypatch, calls)
    monkeypatch.setattr(
        sys,
        "argv",
        ["spawn_agent.py", "--provider", "openai", "--model-id", "m-1", "--prompt", "t"],
    )
    assert asyncio.run(spawn.main()) == 0
    assert calls["create"]["provider"] == "openai"
    assert calls["create"]["model_id"] == "m-1"
    assert "deployment catalog" in skill_text
    monkeypatch.setattr(
        sys, "argv", ["spawn_agent.py", "--model-id", "bad id;rm", "--prompt", "t"]
    )
    assert asyncio.run(spawn.main()) == 2


@pytest.mark.spec("US-AGENT-SPAWNER-R002")
def test_security_boundaries(
    spawn, skill_text: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No credential arguments, MCP isolation on, retired flags refused."""
    help_text = _run("--help").stdout.lower()
    for retired in ("api-key", "base-url", "env-file", "insecure", "verify"):
        assert retired not in help_text
        refused = _run("--prompt", "t", f"--{retired}", "x")
        assert refused.returncode == 2
        assert "unrecognized arguments" in refused.stderr
    calls: dict = {}
    _install_fake_runtime(monkeypatch, calls)
    monkeypatch.setattr(sys, "argv", ["spawn_agent.py", "--prompt", "t"])
    assert asyncio.run(spawn.main()) == 0
    assert calls["create"]["isolate_mcp"] is True
    assert "Never put credentials in arguments" in skill_text
    assert "AgentConfig" in skill_text
    assert "XDG" in skill_text


@pytest.mark.spec("US-AGENT-SPAWNER-R003.1")
def test_recovery_unknown_model(skill_text: str) -> None:
    """Recovery: pick an id from the AgentConfig catalog or omit the flags."""
    row = _failure_row(skill_text, "Unknown provider or model")
    assert "CHAT_MODELS" in row
    assert "AgentConfig catalog" in row
    assert "omit the flags" in row


@pytest.mark.spec("US-AGENT-SPAWNER-R003.2")
def test_recovery_unrecognized_arg(skill_text: str) -> None:
    """Recovery: remove retired flags and configure through AgentConfig."""
    row = _failure_row(skill_text, "Unrecognized argument")
    assert "Remove them" in row
    assert "AgentConfig" in row
    assert "XDG" in row


@pytest.mark.spec("US-AGENT-SPAWNER-R003.3")
def test_recovery_no_mcp(
    spawn, skill_text: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Recovery: the child takes MCP_CONFIG and MCP_URL from AgentConfig."""
    row = _failure_row(skill_text, "No MCP tools")
    assert "MCP_CONFIG" in row
    assert "MCP_URL" in row
    assert "re-run" in row
    calls: dict = {}
    _install_fake_runtime(monkeypatch, calls)
    monkeypatch.setattr(sys, "argv", ["spawn_agent.py", "--prompt", "t"])
    assert asyncio.run(spawn.main()) == 0
    assert calls["create"]["mcp_url"] == "http://mcp.invalid/mcp"
    assert calls["create"]["mcp_config"] == "mcp_config.json"
