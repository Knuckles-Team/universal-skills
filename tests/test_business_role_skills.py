"""Business role workflow skill tests (US-BUSINESS-ROLES)."""

from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "universal_skills" / "skills"

BUSINESS_SKILLS = [
    "order-to-cash",
    "month-end-close",
    "sales-tax-preparation",
    "compliance-calendar",
    "customer-care-triage",
    "procurement-reorder",
    "production-batch-record",
    "website-release",
    "host-upkeep",
    "security-sentinel",
    "owner-weekly-digest",
]


def _frontmatter(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    _, head, body = text.split("---", 2)
    return yaml.safe_load(head), body


def _version() -> str:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    return project["version"]


def _folders() -> list[Path]:
    return sorted(p.parent for p in SKILLS.glob("*/SKILL.md"))


def _catalog() -> set[str]:
    """Skills of this repository plus the connector skills the served catalog adds."""
    local = {p.name for p in _folders()}
    served = (ROOT / "tests" / "fixtures" / "business_roles_catalog.txt").read_text()
    return local | {line.strip() for line in served.splitlines() if line.strip()}


def _skill_text(name: str) -> tuple[dict, str]:
    path = SKILLS / name / "SKILL.md"
    return _frontmatter(path)


# -- R001.1: Profile-driven --


@pytest.mark.spec("US-BUSINESS-ROLES-R001.1")
def test_skills_read_profile_not_constants() -> None:
    """Each skill must have a Profile inputs section and no hardcoded business names."""
    for name in BUSINESS_SKILLS:
        meta, body = _skill_text(name)
        # Must have Profile inputs section
        assert re.search(r"## Profile inputs", body), \
            f"{name}: missing Profile inputs section"
        # Must not contain hardcoded business names
        forbidden = [
            "acme", "globex", "wayne", "stark", "wayne",
            "my company", "your company", "example business",
            "the united states", "the eu", "european union",
        ]
        for word in forbidden:
            assert word not in body.lower(), \
                f"{name}: contains hardcoded '{word}'"
        # Must read the profile through the served read operation and stop when a field is absent
        profile = re.search(r"## Profile inputs\n(.*?)(?=## )", body, re.S)
        assert profile, name
        assert 'op="eg.storage.KvGet"' in profile.group(1), name
        assert '"namespace": "business.profile"' in profile.group(1), name
        assert "Stop and ask the owner when a field" in profile.group(1), name


# -- R001.2: Gate step --


@pytest.mark.spec("US-BUSINESS-ROLES-R001.2")
def test_every_skill_declares_gate() -> None:
    """Each skill must have a Gate section naming an approval type."""
    gate_types = ["publish", "money", "legal filing", "production",
                  "production quality"]
    for name in BUSINESS_SKILLS:
        _, body = _skill_text(name)
        assert re.search(r"## Gate", body), f"{name}: missing Gate section"
        gate_section = re.search(r"## Gate\n(.*?)(?=## )", body, re.S)
        assert gate_section, f"{name}: Gate section has no content"
        # At least one gate type must appear
        found_gate = False
        for gt in gate_types:
            if gt in gate_section.group(1).lower():
                found_gate = True
                break
        assert found_gate, \
            f"{name}: Gate section does not name a gate type"
        # Must reach the gate through the served approval operation and not proceed without a grant
        assert 'op="approvals.get"' in gate_section.group(1), name
        assert "state is `approved`" in gate_section.group(1), name
        assert "ends the run at the gate" in gate_section.group(1), name


# -- R001.3: Composition only --


@pytest.mark.spec("US-BUSINESS-ROLES-R001.3")
def test_composed_skills_exist() -> None:
    """Each Composes section must list at least one skill and hold no script."""
    for name in BUSINESS_SKILLS:
        _, body = _skill_text(name)
        composes_match = re.search(r"## Composes\n(.*?)(?=## )", body, re.S)
        assert composes_match, f"{name}: missing Composes section"
        composes_text = composes_match.group(1).strip()
        # Must list at least one skill reference
        listed = re.findall(r"`([^`]+)`", composes_text)
        assert len(listed) >= 1, f"{name}: no skills listed in Composes"
        catalog = _catalog()
        for skill in listed:
            assert skill in catalog, f"{name}: composed skill {skill} is not in the catalog"
        # No script files in the skill folder (composition only)
        skill_dir = SKILLS / name
        scripts_dir = skill_dir / "scripts"
        assert not scripts_dir.is_dir(), \
            f"{name}: has a scripts directory (should be composition only)"
        # The compiled spec adds only its source file and its eval prompts.
        assert sorted(p.name for p in skill_dir.iterdir()) == ["SKILL.md", "evals", "skill.spec.yml"], name
        assert sorted(p.name for p in (skill_dir / "evals").iterdir()) == ["prompts.jsonl"], name


# -- R001.4: Portable and small-model friendly --


@pytest.mark.spec("US-BUSINESS-ROLES-R001.4")
def test_skill_shape_limits() -> None:
    """Each skill must pass portability, have at most 150 lines and numbered steps."""
    for name in BUSINESS_SKILLS:
        meta, body = _skill_text(name)
        # Portability: name matches folder
        assert meta["name"] == name
        assert isinstance(meta["description"], str) and len(meta["description"]) <= 1024
        assert meta["metadata"]["domain"] == "business-roles"
        assert meta["metadata"]["skill_type"] == "skill"
        assert meta["metadata"]["version"] == _version()
        # Lines count (body only, excluding frontmatter)
        line_count = len(body.splitlines())
        assert line_count <= 150, f"{name}: body has {line_count} lines, max 150"
        # Must have numbered steps
        steps_match = re.search(r"## Steps\n(.*?)(?=## )", body, re.S)
        assert steps_match, f"{name}: no Steps section"
        numbered = re.findall(r"^\s*\d+\.\s+", steps_match.group(1), re.M)
        assert len(numbered) >= 3, f"{name}: fewer than 3 numbered steps"


# -- R002: order-to-cash --


@pytest.mark.spec("US-BUSINESS-ROLES-R002")
def test_order_to_cash_flow() -> None:
    """order-to-cash must follow a paid order through to reconciliation."""
    _, body = _skill_text("order-to-cash")
    assert "erpnext-accounting" in body
    assert "erpnext-inventory" in body
    assert "listmonk-transactional-messaging" in body
    steps_match = re.search(r"## Steps\n(.*?)(?=## )", body, re.S)
    steps_text = steps_match.group(1).lower()
    assert "payment" in steps_text
    assert "sales order" in steps_text or "erp" in steps_text
    assert "fulfilment" in steps_text or "inventory" in steps_text
    assert "reconcil" in steps_text


# -- R003: month-end-close --


@pytest.mark.spec("US-BUSINESS-ROLES-R003")
def test_month_end_close_flow() -> None:
    """month-end-close must match payouts and list unmatched items."""
    _, body = _skill_text("month-end-close")
    assert "erpnext-accounting" in body
    assert "firefly-iii-transaction-ledger" in body
    steps_match = re.search(r"## Steps\n(.*?)(?=## )", body, re.S)
    steps_text = steps_match.group(1).lower()
    assert "payout" in steps_text or "ledger" in steps_text
    assert "unmatched" in steps_text or "mismatch" in steps_text
    assert "closing checklist" in steps_text or "checklist" in steps_text
    # Must not post
    assert "never posts" in body.lower() or "do not post" in body.lower() or \
           "stop before" in body.lower()


# -- R004: sales-tax-preparation --


@pytest.mark.spec("US-BUSINESS-ROLES-R004")
def test_sales_tax_stops_at_filing_gate() -> None:
    """sales-tax-preparation must compute and prepare but not file."""
    _, body = _skill_text("sales-tax-preparation")
    assert "erpnext-accounting" in body
    assert "legal-peripherals-entity-compliance-tracker" in body
    assert "legal filing" in body.lower() or "legal-filing" in body.lower()
    assert "stop before" in body.lower() or "never files" in body.lower()


# -- R005: compliance-calendar --


@pytest.mark.spec("US-BUSINESS-ROLES-R005")
def test_compliance_calendar_recurrence_and_evidence() -> None:
    """compliance-calendar must keep obligations and require evidence."""
    _, body = _skill_text("compliance-calendar")
    assert "legal-peripherals-entity-compliance-tracker" in body
    assert "legal-peripherals-compliance-watch" in body
    assert "paperless-ngx-document-management" in body
    assert "recurrence" in body.lower() or "due date" in body.lower()
    assert "evidence" in body.lower() or "attached evidence" in body.lower()


# -- R006: customer-care-triage --


@pytest.mark.spec("US-BUSINESS-ROLES-R006")
def test_customer_care_drafts_and_gates() -> None:
    """customer-care-triage must classify, draft and gate replies."""
    _, body = _skill_text("customer-care-triage")
    assert "microsoft-mail-operations" in body
    assert "servicenow-knowledge" in body
    assert "publish" in body.lower()
    assert "classify" in body.lower() or "intend" in body.lower() or "urgency" in body.lower()
    assert "draft" in body.lower()


# -- R007: procurement-reorder --


@pytest.mark.spec("US-BUSINESS-ROLES-R007")
def test_procurement_drafts_po_at_money_gate() -> None:
    """procurement-reorder must draft PO at money gate."""
    _, body = _skill_text("procurement-reorder")
    assert "erpnext-inventory" in body
    assert "erpnext-accounting" in body
    assert "purchase order" in body.lower() or "po" in body.lower()
    assert "money gate" in body.lower() or "money gate" in body.lower()


# -- R008: production-batch-record --


@pytest.mark.spec("US-BUSINESS-ROLES-R008")
def test_batch_record_traces_both_ways() -> None:
    """production-batch-record must link lots and answer trace queries."""
    _, body = _skill_text("production-batch-record")
    assert "erpnext-inventory" in body
    assert "paperless-ngx-document-management" in body
    assert "lot" in body.lower()
    assert "trace" in body.lower() or "bidirectional" in body.lower()
    assert "production quality" in body.lower()


# -- R009: website-release --


@pytest.mark.spec("US-BUSINESS-ROLES-R009")
def test_website_release_pins_digest() -> None:
    """website-release must use digest-pinned builds and refuse tag-only."""
    _, body = _skill_text("website-release")
    assert "gitlab-merge-request-create" in body
    assert "gitlab-pipelines" in body
    assert "digest" in body.lower()
    assert "publish" in body.lower()
    assert "tag-only" in body.lower() or "refuse" in body.lower()


# -- R010: host-upkeep --


@pytest.mark.spec("US-BUSINESS-ROLES-R010")
def test_host_upkeep_reports_lapsed_duties() -> None:
    """host-upkeep must track duties and list lapsed items."""
    _, body = _skill_text("host-upkeep")
    assert "tunnel-manager-remote-execution" in body
    assert "tunnel-manager-host-inventory" in body
    assert "ssl-certificate-sweep" in body
    assert "lapsed" in body.lower() or "lapse" in body.lower()


# -- R011: security-sentinel --


@pytest.mark.spec("US-BUSINESS-ROLES-R011")
def test_security_sentinel_proposes_only() -> None:
    """security-sentinel must propose fixes but apply none."""
    _, body = _skill_text("security-sentinel")
    assert "github-dependabot-review" in body
    assert "gitlab-vulnerabilities" in body
    assert "okta-access-management" in body
    assert "security-tools" in body
    assert "propose" in body.lower()
    assert "apply none" in body.lower() or "never apply" in body.lower() or \
           "applies none" in body.lower()


# -- R012: owner-weekly-digest --


@pytest.mark.spec("US-BUSINESS-ROLES-R012")
def test_weekly_digest_sections() -> None:
    """owner-weekly-digest must gather the four required sections."""
    _, body = _skill_text("owner-weekly-digest")
    assert "lgtm-grafana-dashboards" in body
    assert "plane-my-priority-queue" in body
    assert "mattermost-channel-messaging" in body
    steps_match = re.search(r"## Steps\n(.*?)(?=## )", body, re.S)
    steps_text = steps_match.group(1).lower()
    assert "approval" in steps_text or "pending" in steps_text
    assert "kpi" in steps_text
    assert "obligation" in steps_text or "overdue" in steps_text
    assert "incident" in steps_text


# -- R013: run record shape --


@pytest.mark.spec("US-BUSINESS-ROLES-R013")
def test_run_record_shape() -> None:
    """Each skill ends a run with one record of done items, exceptions and the next gate."""
    for name in BUSINESS_SKILLS:
        _, body = _skill_text(name)
        record = re.search(r"## Run record\n(.*?)(?=\n## |\Z)", body, re.S)
        assert record, f"{name}: missing Run record section"
        text = record.group(1)
        for field in ("done", "exceptions", "next_gate"):
            assert f"`{field}`" in text, f"{name}: record has no {field} field"
        assert "one record" in text, name
        # The record is the last section, so a run ends with it.
        assert body.rstrip().endswith(text.rstrip()), name
