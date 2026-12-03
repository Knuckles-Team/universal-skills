"""US-BUSINESS-ROLES-R014: a role run reaches its approval gate against a served fixture."""

from __future__ import annotations

import asyncio
import importlib
import json
import re
import sys
from pathlib import Path

import pytest

from arbora_fixture import CLIENT_DOUBLE, TOKEN, FixtureArbora

SKILL = (
    Path(__file__).resolve().parent.parent
    / "universal_skills"
    / "skills"
    / "order-to-cash"
    / "SKILL.md"
)
PROFILE = {
    "payment_processor": "processor",
    "erp_system": "erp",
    "fulfillment_system": "inventory",
    "outbound_mail": True,
}


def _handlers(approval_state: str) -> dict:
    return {
        "eg.storage.KvGet": lambda params: {"value": PROFILE},
        "fleet.call": lambda params: {"result": {"ok": True}},
        "approvals.get": lambda params: {"item": {"state": approval_state}},
    }


def _steps(text: str) -> list[str]:
    section = re.search(r"## Steps\n(.*?)(?=\n## )", text, re.S)
    assert section
    parts = re.split(r"\n(?=\d+\. )", section.group(1).strip())
    return [s for s in parts if re.match(r"\d+\. ", s)]


async def _run_role_loop(base_url: str) -> str:
    """Replay the skill the way a role agent does: profile, steps in order, stop at the gate."""
    from arbora.client.http import HttpTransport
    from arbora.client.invoke import invoke

    transport = HttpTransport(base_url, TOKEN)
    text = SKILL.read_text(encoding="utf-8")
    profile_call = re.search(r'op="(eg\.storage\.KvGet)"`\s+and\s+`params=(\{.*?\})`', text, re.S)
    assert profile_call
    reply = await invoke(transport, profile_call.group(1), json.loads(profile_call.group(2)))
    profile = reply["result"]["value"]
    for step in _steps(text):
        assert 'op="fleet.call"' in step
        number = step.split(".", 1)[0]
        gated = "wait for a grant" in step and profile["outbound_mail"]
        if gated:
            gate = await invoke(transport, "approvals.get", {"approval_id": "gate-1"})
            if gate["result"]["item"]["state"] != "approved":
                return "stopped at the publish gate"
        args = {"server": "connector", "tool": f"step-{number}", "arguments": {}}
        await invoke(transport, "fleet.call", args)
    return "finished"


@pytest.fixture()
def arbora_client(monkeypatch: pytest.MonkeyPatch):
    """Make ``arbora.client`` importable from the stand-in and drop it afterwards."""
    monkeypatch.syspath_prepend(str(CLIENT_DOUBLE))
    for name in [n for n in sys.modules if n == "arbora" or n.startswith("arbora.")]:
        monkeypatch.delitem(sys.modules, name)
    importlib.invalidate_caches()
    yield
    for name in [n for n in sys.modules if n == "arbora" or n.startswith("arbora.")]:
        sys.modules.pop(name, None)


@pytest.mark.spec("US-BUSINESS-ROLES-R014")
@pytest.mark.usefixtures("arbora_client")
def test_order_to_cash_reaches_gate() -> None:
    """Profile read, then the ERP calls, then one approval read; nothing runs without a grant."""
    with FixtureArbora(_handlers("pending")) as arbora:
        outcome = asyncio.run(_run_role_loop(arbora.url))
    assert outcome == "stopped at the publish gate"
    assert arbora.ops == ["eg.storage.KvGet", "fleet.call", "fleet.call", "fleet.call", "approvals.get"]
    assert {auth for _, _, auth in arbora.calls} == {f"Bearer {TOKEN}"}
    assert [c["tool"] for op, c, _ in arbora.calls if op == "fleet.call"] == ["step-1", "step-2", "step-3"]


@pytest.mark.spec("US-BUSINESS-ROLES-R014")
@pytest.mark.usefixtures("arbora_client")
def test_order_to_cash_continues_after_a_grant() -> None:
    """With a grant the same loop sends the message and reconciles."""
    with FixtureArbora(_handlers("approved")) as arbora:
        outcome = asyncio.run(_run_role_loop(arbora.url))
    assert outcome == "finished"
    assert [c["tool"] for op, c, _ in arbora.calls if op == "fleet.call"][-2:] == ["step-4", "step-5"]


@pytest.mark.spec("US-BUSINESS-ROLES-R014")
def test_every_operation_a_skill_names_is_registered() -> None:
    """No skill names an operation id the real registry lacks."""
    from arbora_fixture import OPS_SNAPSHOT

    skills = SKILL.parent.parent
    named = {
        op
        for path in skills.glob("*/SKILL.md")
        for op in re.findall(r'op="([a-z][a-z_.A-Z]*\.[a-z_.A-Z]+)"', path.read_text(encoding="utf-8"))
    }
    assert named
    assert named <= set(OPS_SNAPSHOT["ops"]), sorted(named - set(OPS_SNAPSHOT["ops"]))
