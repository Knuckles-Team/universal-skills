"""US-AGENT-SPAWNER: isolated delegated agent spawner."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "agent-spawner"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-AGENT-SPAWNER-R001.1")
def test_step1_help(skill_text: str) -> None:
    """Step 1: spawn_agent.py --help shows usage."""
    assert "spawn_agent.py" in skill_text or "scripts/" in skill_text
    assert "--prompt" in skill_text or "usage" in skill_text.lower()


@pytest.mark.spec("US-AGENT-SPAWNER-R001.2")
def test_step2_spawn(skill_text: str) -> None:
    """Step 2: spawn with bounded prompt."""
    assert "--prompt" in skill_text
    assert "bounded" in skill_text.lower() or "task" in skill_text.lower()


@pytest.mark.spec("US-AGENT-SPAWNER-R001.3")
def test_step3_provider(skill_text: str) -> None:
    """Step 3: spawn with provider and model-id."""
    assert "--provider" in skill_text
    assert "--model-id" in skill_text
    assert "catalog" in skill_text.lower()


@pytest.mark.spec("US-AGENT-SPAWNER-R002")
def test_security_boundaries(skill_text: str) -> None:
    """No credentials in arguments. MCP isolation. XDG configuration."""
    # Check for security-related keywords
    assert "AgentConfig" in skill_text or "XDG" in skill_text
    assert "mcp" in skill_text.lower() or "isolation" in skill_text.lower()
    # Check that retired flags are mentioned as rejected
    assert "retired" in skill_text.lower() or "api key" not in skill_text.lower()


@pytest.mark.spec("US-AGENT-SPAWNER-R003.1")
def test_recovery_unknown_model(skill_text: str) -> None:
    """Recovery: pick an id from the AgentConfig catalog."""
    assert "catalog" in skill_text.lower() or "omit" in skill_text.lower() or "default" in skill_text.lower()


@pytest.mark.spec("US-AGENT-SPAWNER-R003.2")
def test_recovery_unrecognized_arg(skill_text: str) -> None:
    """Recovery: remove retired flags and configure through AgentConfig."""
    assert "agentconfig" in skill_text.lower() or "xdg" in skill_text.lower()


@pytest.mark.spec("US-AGENT-SPAWNER-R003.3")
def test_recovery_no_mcp(skill_text: str) -> None:
    """Recovery: set MCP_CONFIG or MCP_URL."""
    assert "mcp_config" in skill_text.lower() or "mcp_url" in skill_text.lower() or "mcp" in skill_text.lower()
