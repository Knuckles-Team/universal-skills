"""US-INFRASTRUCTURE-MONITOR: the cron health-monitoring workflow skill."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest
import yaml

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "infrastructure-monitor"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text() -> str:
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.fixture()
def frontmatter(skill_text: str) -> dict:
    """The skill's metadata block: cron, type and tags live under ``metadata``."""
    return yaml.safe_load(skill_text.split("---", 2)[1])["metadata"]


def _section(text: str, heading: str) -> str:
    match = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    assert match, heading
    return match.group(1)


def _step(text: str, number: int) -> str:
    items = re.split(r"\n(?=\d+\. )", _section(text, "Steps").strip())
    return dict((int(i.split(".", 1)[0]), i) for i in items)[number]


def _workflow_step(text: str, number: int, name: str) -> str:
    match = re.search(rf"^### Step {number}: {name}\n(.*?)(?=^### |^## )", text, re.M | re.S)
    assert match, name
    return match.group(1)


def _failure_row(text: str, label: str) -> str:
    rows = [r for r in _section(text, "Failure recovery").splitlines() if r.startswith("|")]
    matches = [r for r in rows if label in r.split("|")[1]]
    assert len(matches) == 1, label
    return matches[0]


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R001.1")
def test_step1_containers(skill_text: str) -> None:
    """Step 1: portainer_list_containers, every service present and healthy."""
    assert "`portainer_list_containers()`" in _workflow_step(skill_text, 1, "container-health")
    step = _step(skill_text, 1)
    assert "portainer_list_containers()" in step
    assert "none is unhealthy or restarting" in step


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R001.2")
def test_step2_traces(skill_text: str) -> None:
    """Step 2: langfuse traces tagged finance, error traces noted."""
    assert 'langfuse_trace_list(tags=["finance"])' in _workflow_step(skill_text, 2, "error-traces")
    assert "error traces are noted" in _step(skill_text, 2)


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R001.3")
def test_step3_resources(skill_text: str) -> None:
    """Step 3: systems_manager readings for disk, memory and CPU on every node."""
    assert "`systems_manager`" in _workflow_step(skill_text, 3, "system-resources")
    step = _step(skill_text, 3)
    for resource in ("disk", "memory", "CPU"):
        assert resource in step
    assert "each node returned a reading for all three resources" in step


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R001.4")
def test_step4_dns(skill_text: str) -> None:
    """Step 4: technitium_dns_get_records, every service name resolves."""
    assert "`technitium_dns_get_records()`" in _workflow_step(skill_text, 4, "dns-check")
    assert "every trading service name resolves to a record" in _step(skill_text, 4)


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R001.5")
def test_step5_persist(skill_text: str) -> None:
    """Step 5: graph_write adds a HealthSnapshot node and returns its id."""
    call = 'graph_write(action="add_node", node_type="HealthSnapshot"'
    assert call in _workflow_step(skill_text, 5, "kg-persist")
    step = _step(skill_text, 5)
    assert call in step
    assert "returns a node id" in step


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R001.6")
def test_step6_discover(skill_text: str, tmp_path: Path) -> None:
    """Step 6: the named log filter keeps error, warn and timeout lines and lists each rule."""
    step = _step(skill_text, 6)
    assert 'grep -iE "error|warn|timeout"' in step
    assert "lists each recommended rule" in step
    log = tmp_path / "container.log"
    log.write_text("ok start\nERROR db down\nwarn slow\nrequest Timeout\nok done\n")
    found = subprocess.run(
        ["grep", "-iE", "error|warn|timeout", str(log)],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    assert found == ["ERROR db down", "warn slow", "request Timeout"]


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R002")
def test_max_concurrent(frontmatter: dict, skill_text: str) -> None:
    """Cron runs are single-concurrent."""
    assert frontmatter["cron"]["max_concurrent"] == 1
    assert "max_concurrent: 1" in _failure_row(skill_text, "overlaps the previous one")


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R003.1")
def test_recovery_portainer(skill_text: str) -> None:
    """Recovery: confirm the MCP server, record the failure in the snapshot, alert."""
    row = _failure_row(skill_text, "`portainer_list_containers()` errors")
    assert "Confirm the portainer MCP server is reachable" in row
    assert "failed in the HealthSnapshot" in row
    assert "alert" in row


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R003.2")
def test_recovery_langfuse(skill_text: str) -> None:
    """Recovery: query without the tag filter and flag the missing tag."""
    row = _failure_row(skill_text, "`langfuse_trace_list` returns nothing")
    assert "without the tag filter" in row
    assert "flag the missing tag" in row


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R003.3")
def test_recovery_graph_write(skill_text: str) -> None:
    """Recovery: run natively and store the snapshot once graph_write succeeds."""
    row = _failure_row(skill_text, "`graph_write` is rejected")
    assert "natively" in row
    assert "store the snapshot once `graph_write` succeeds" in row


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R003.4")
def test_recovery_cron_overlap(skill_text: str) -> None:
    """Recovery: inspect the previous run's slow step and raise its timeout."""
    row = _failure_row(skill_text, "overlaps the previous one")
    assert "previous run's slow step" in row
    assert "raise its timeout" in row


@pytest.mark.spec("US-INFRASTRUCTURE-MONITOR-R004")
def test_cron_schedule(frontmatter: dict, skill_text: str) -> None:
    """The workflow runs every fifteen minutes: minutes 0, 15, 30 and 45."""
    cron = frontmatter["cron"]
    assert cron["minute"] == "0,15,30,45"
    assert cron["enabled"] is True
    assert frontmatter["skill_type"] == "workflow"
    assert "Cron: every 15 minutes" in skill_text
