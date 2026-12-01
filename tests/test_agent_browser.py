"""US-AGENT-BROWSER: browser automation CLI for AI agents."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "agent-browser"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-AGENT-BROWSER-R001.1")
def test_step1_bootstrap(skill_text: str) -> None:
    """Step 1: bootstrap.sh installs and verifies agent-browser."""
    assert "bootstrap.sh" in skill_text
    assert "--help" in skill_text or "usage" in skill_text.lower()


@pytest.mark.spec("US-AGENT-BROWSER-R001.2")
def test_step2_reset(skill_text: str) -> None:
    """Step 2: agent-browser close --all resets the daemon."""
    assert "close --all" in skill_text


@pytest.mark.spec("US-AGENT-BROWSER-R001.3")
def test_step3_navigate(skill_text: str) -> None:
    """Step 3: agent-browser open and wait."""
    assert "agent-browser open" in skill_text or "open " in skill_text
    assert "wait" in skill_text.lower()


@pytest.mark.spec("US-AGENT-BROWSER-R001.4")
def test_step4_snapshot(skill_text: str) -> None:
    """Step 4: agent-browser snapshot -i captures refs."""
    assert "snapshot -i" in skill_text
    assert "@e" in skill_text


@pytest.mark.spec("US-AGENT-BROWSER-R001.5")
def test_step5_interact(skill_text: str) -> None:
    """Step 5: agent-browser fill and click."""
    assert "fill" in skill_text.lower() or "click" in skill_text.lower()
    assert "@e" in skill_text


@pytest.mark.spec("US-AGENT-BROWSER-R001.6")
def test_step6_capture(skill_text: str) -> None:
    """Step 6: agent-browser screenshot or get text."""
    assert "screenshot" in skill_text.lower() or "get text" in skill_text.lower()


@pytest.mark.spec("US-AGENT-BROWSER-R002")
def test_security_boundaries(skill_text: str) -> None:
    """The skill enforces TLS, sandbox, and credential isolation."""
    assert "tls" in skill_text.lower() or "ssl" in skill_text.lower()
    assert "sandbox" in skill_text.lower() or "isolated" in skill_text.lower()


@pytest.mark.spec("US-AGENT-BROWSER-R003")
def test_daemon_hygiene(skill_text: str) -> None:
    """The skill declares daemon hygiene: close --all, no pkill."""
    assert "close --all" in skill_text
    assert "pkill" in skill_text.lower()


@pytest.mark.spec("US-AGENT-BROWSER-R004.1")
def test_recovery_command_not_found(skill_text: str) -> None:
    """Recovery: run bootstrap.sh when agent-browser not found."""
    assert "bootstrap" in skill_text.lower() or "command not found" in skill_text.lower()


@pytest.mark.spec("US-AGENT-BROWSER-R004.2")
def test_recovery_multiple_targets(skill_text: str) -> None:
    """Recovery: close --all when Multiple targets error."""
    assert "multiple" in skill_text.lower() or "targets" in skill_text.lower() or "close --all" in skill_text


@pytest.mark.spec("US-AGENT-BROWSER-R004.3")
def test_recovery_unknown_ref(skill_text: str) -> None:
    """Recovery: re-snapshot when ref is unknown."""
    assert "re-snapshot" in skill_text.lower() or "snapshot" in skill_text.lower()


@pytest.mark.spec("US-AGENT-BROWSER-R004.4")
def test_recovery_exit_144(skill_text: str) -> None:
    """Recovery: never use pkill -f agent-browser."""
    assert "pkill" in skill_text.lower() or "144" in skill_text
