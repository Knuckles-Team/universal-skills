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
        "processor.read": lambda params: {"paid": True},
        "erp.create_sales_order": lambda params: {"sales_order": "SO-1"},
        "inventory.reserve": lambda params: {"reserved": True},
        "approvals.get": lambda params: {"item": {"state": approval_state}},
        "messaging.send": lambda params: {"sent": True},
        "erp.reconcile": lambda params: {"matched": True},
    }


def _steps(text: str) -> list[str]:
    section = re.search(r"## Steps\n(.*?)(?=\n## )", text, re.S)
    assert section
    return [s for s in re.split(r"\n(?=\d+\. )", section.group(1).strip())]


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
        op = re.search(r'op="([^"]+)"', step)
        assert op
        gated = "wait for a grant" in step and profile["outbound_mail"]
        if gated:
            gate = await invoke(transport, "approvals.get", {"approval_id": "gate-1"})
            if gate["result"]["item"]["state"] != "approved":
                return "stopped at the publish gate"
        await invoke(transport, op.group(1), {"step": step.split(".", 1)[0]})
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
    assert arbora.ops == [
        "eg.storage.KvGet",
        "processor.read",
        "erp.create_sales_order",
        "inventory.reserve",
        "approvals.get",
    ]
    assert {auth for _, _, auth in arbora.calls} == {f"Bearer {TOKEN}"}
    assert "messaging.send" not in arbora.ops
    assert "erp.reconcile" not in arbora.ops


@pytest.mark.spec("US-BUSINESS-ROLES-R014")
@pytest.mark.usefixtures("arbora_client")
def test_order_to_cash_continues_after_a_grant() -> None:
    """With a grant the same loop sends the message and reconciles."""
    with FixtureArbora(_handlers("approved")) as arbora:
        outcome = asyncio.run(_run_role_loop(arbora.url))
    assert outcome == "finished"
    assert arbora.ops[-2:] == ["messaging.send", "erp.reconcile"]
