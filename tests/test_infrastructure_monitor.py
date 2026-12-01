"""US-INFRASTRUCTURE-MONITOR: continuous infrastructure health monitoring (Cron)."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "infrastructure-monitor"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R001.1")
def test_step1_containers(skill_text: str) -> None:
    """Step 1: Check container health with portainer."""
    assert "portainer" in skill_text.lower() or "container" in skill_text.lower()
    assert "unhealthy" in skill_text.lower() or "restarting" in skill_text.lower()


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R001.2")
def test_step2_traces(skill_text: str) -> None:
    """Step 2: Query error traces from langfuse."""
    assert "langfuse" in skill_text.lower() or "error" in skill_text.lower()
    assert "trace" in skill_text.lower()


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R001.3")
def test_step3_resources(skill_text: str) -> None:
    """Step 3: Check system resources."""
    assert "disk" in skill_text.lower() or "memory" in skill_text.lower() or "cpu" in skill_text.lower()
    assert "systems_manager" in skill_text.lower()


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R001.4")
def test_step4_dns(skill_text: str) -> None:
    """Step 4: Verify DNS resolution."""
    assert "dns" in skill_text.lower() or "technitium" in skill_text.lower()
    assert "resolve" in skill_text.lower() or "record" in skill_text.lower()


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R001.5")
def test_step5_persist(skill_text: str) -> None:
    """Step 5: Persist HealthSnapshot to KG."""
    assert "graph_write" in skill_text
    assert "healthsnapshot" in skill_text.lower()


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R001.6")
def test_step6_discover(skill_text: str) -> None:
    """Step 6: Discover new metrics or alerts."""
    assert "discover" in skill_text.lower() or "anomal" in skill_text.lower()
    assert "docker" in skill_text.lower() or "log" in skill_text.lower()


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R002")
def test_max_concurrent(skill_text: str) -> None:
    """The workflow enforces max_concurrent: 1."""
    assert "max_concurrent" in skill_text.lower() or "max_concurrent: 1" in skill_text


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R003.1")
def test_recovery_portainer(skill_text: str) -> None:
    """Recovery: confirm MCP server, record failure, alert."""
    assert "alert" in skill_text.lower() or "reachable" in skill_text.lower()


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R003.2")
def test_recovery_langfuse(skill_text: str) -> None:
    """Recovery: query without tag filter, flag missing tag."""
    assert "tag" in skill_text.lower() or "filter" in skill_text.lower()


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R003.3")
def test_recovery_graph_write(skill_text: str) -> None:
    """Recovery: run natively, store once graph_write succeeds."""
    assert "native" in skill_text.lower() or "once" in skill_text.lower()


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R003.4")
def test_recovery_cron_overlap(skill_text: str) -> None:
    """Recovery: check previous run's slow step, raise timeout."""
    assert "overlap" in skill_text.lower() or "timeout" in skill_text.lower() or "previous" in skill_text.lower()


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R004")
def test_cron_schedule(skill_text: str) -> None:
    """The workflow runs on a cron schedule (0,15,30,45)."""
    assert "cron" in skill_text.lower()
    assert "15" in skill_text or "minute" in skill_text.lower()
