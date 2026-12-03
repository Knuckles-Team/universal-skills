"""US-AGENT-BROWSER: browser automation CLI for AI agents."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

SKILL_DIR = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "agent-browser"
)
SKILL = SKILL_DIR / "SKILL.md"
BOOTSTRAP = SKILL_DIR / "bootstrap.sh"


@pytest.fixture()
def skill_text() -> str:
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


def _section(text: str, heading: str) -> str:
    match = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    assert match, heading
    return match.group(1)


def _step(text: str, number: int) -> str:
    steps = re.findall(r"^(\d+)\. (.*(?:\n {3}- .*)*)$", _section(text, "Steps"), re.M)
    return dict((int(n), body) for n, body in steps)[number]


def _failure_row(text: str, label: str) -> str:
    rows = [r for r in _section(text, "Failure recovery").splitlines() if r.startswith("|")]
    matches = [r for r in rows if label in r]
    assert len(matches) == 1, label
    return matches[0]


def _bootstrap(tmp_path: Path, with_cli: bool) -> subprocess.CompletedProcess[str]:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    if with_cli:
        cli = bin_dir / "agent-browser"
        cli.write_text("#!/bin/sh\necho 'usage: agent-browser <command>'\n")
        cli.chmod(0o755)
    env = {
        "HOME": str(tmp_path),
        "PATH": f"{bin_dir}:/usr/bin:/bin",
    }
    return subprocess.run(
        ["bash", str(BOOTSTRAP)],
        capture_output=True,
        text=True,
        env=env,
        check=False,
        timeout=60,
    )


@pytest.mark.spec("US-AGENT-BROWSER-R001.1")
def test_step1_bootstrap(skill_text: str, tmp_path: Path) -> None:
    """Step 1: bootstrap.sh succeeds with the CLI present and prints its version line."""
    step = _step(skill_text, 1)
    assert "bash <skill-dir>/bootstrap.sh" in step
    assert "agent-browser --help" in step
    result = _bootstrap(tmp_path, with_cli=True)
    assert result.returncode == 0
    assert "[agent-browser] CLI: usage: agent-browser" in result.stdout


@pytest.mark.spec("US-AGENT-BROWSER-R001.2")
def test_step2_reset(skill_text: str) -> None:
    """Step 2: close --all resets the daemon before the next open."""
    step = _step(skill_text, 2)
    assert "agent-browser close --all" in step
    assert "Multiple targets" in step
    assert "agent-browser open <url>" in step


@pytest.mark.spec("US-AGENT-BROWSER-R001.3")
def test_step3_navigate(skill_text: str) -> None:
    """Step 3: open, wait for network idle, then read the URL back."""
    step = _step(skill_text, 3)
    assert "agent-browser open <url>" in step
    assert "agent-browser wait --load networkidle" in step
    assert "agent-browser get url" in step


@pytest.mark.spec("US-AGENT-BROWSER-R001.4")
def test_step4_snapshot(skill_text: str) -> None:
    """Step 4: snapshot -i lists @e refs."""
    step = _step(skill_text, 4)
    assert "agent-browser snapshot -i" in step
    assert "`@e` refs" in step
    assert re.search(r"@e1 \[input", skill_text)


@pytest.mark.spec("US-AGENT-BROWSER-R001.5")
def test_step5_interact(skill_text: str) -> None:
    """Step 5: fill and click by ref, then verify with a fresh snapshot."""
    step = _step(skill_text, 5)
    assert 'agent-browser fill @e1 "text"' in step
    assert "agent-browser click @e3" in step
    assert "fresh `agent-browser snapshot -i`" in step


@pytest.mark.spec("US-AGENT-BROWSER-R001.6")
def test_step6_capture(skill_text: str) -> None:
    """Step 6: screenshot or get text."""
    step = _step(skill_text, 6)
    assert "agent-browser screenshot" in step
    assert "agent-browser get text @e1" in step


@pytest.mark.spec("US-AGENT-BROWSER-R002")
def test_security_boundaries(skill_text: str) -> None:
    """TLS verification, the browser sandbox and credential isolation stay on."""
    section = _section(skill_text, "Headless and managed environments")
    assert "sandbox enabled" in section
    assert "certificate, and hostname verification enabled" in section
    assert "Do not retain its" in section
    script = BOOTSTRAP.read_text(encoding="utf-8")
    assert 'AGENT_BROWSER_DISABLE_SANDBOX:-0}" = "1"' in script
    assert 'AGENT_BROWSER_ALLOW_INSECURE_HTTP:-0}" = "1"' in script
    assert "--remote-debugging-address=127.0.0.1" in script


@pytest.mark.spec("US-AGENT-BROWSER-R003")
def test_daemon_hygiene(skill_text: str) -> None:
    """close --all resets the daemon; pkill -f agent-browser is forbidden."""
    section = _section(skill_text, "Daemon hygiene")
    assert "`agent-browser close --all`" in section
    assert "**Do NOT `pkill -f agent-browser`**" in section
    commands = re.findall(r"^\s*(?:\$ )?pkill -f agent-browser\b", skill_text, re.M)
    assert commands == []


@pytest.mark.spec("US-AGENT-BROWSER-R004.1")
def test_recovery_command_not_found(skill_text: str, tmp_path: Path) -> None:
    """Recovery: bootstrap.sh from the skill folder; it refuses an uninstalled CLI."""
    row = _failure_row(skill_text, "agent-browser: command not found")
    assert "source ./bootstrap.sh" in row
    result = _bootstrap(tmp_path, with_cli=False)
    assert result.returncode == 1
    assert "bootstrap installation is disabled" in result.stderr


@pytest.mark.spec("US-AGENT-BROWSER-R004.2")
def test_recovery_multiple_targets(skill_text: str) -> None:
    """Recovery: close --all clears a stale daemon."""
    row = _failure_row(skill_text, "Multiple targets are not supported")
    assert "`agent-browser close --all`" in row


@pytest.mark.spec("US-AGENT-BROWSER-R004.3")
def test_recovery_unknown_ref(skill_text: str) -> None:
    """Recovery: snapshot again and use the new refs."""
    row = _failure_row(skill_text, "unknown ref")
    assert "`agent-browser snapshot -i` again" in row
    assert "new `@e` refs" in row


@pytest.mark.spec("US-AGENT-BROWSER-R004.4")
def test_recovery_exit_144(skill_text: str) -> None:
    """Recovery: never pkill -f agent-browser; use close --all."""
    row = _failure_row(skill_text, "exit 144")
    assert "Never use that pattern" in row
    assert "`agent-browser close --all`" in row
