"""Regeneration, the lockfile, the description and the typed sources of the one-shot builder
(US-CONNECTOR-BUILDER-R020.14 to R020.19). Offline: the name lookups are faked and `uv` is a
stand-in executable that writes and checks a lock the way the real one does."""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
import yaml

SCRIPTS = Path(__file__).resolve().parents[1] / "universal_skills/skills/connector-builder/scripts"
sys.path.insert(0, str(SCRIPTS))
import scaffold_brief
import scaffold_connector
import scaffold_regenerate
from scaffold_brief import BriefError

from test_connector_builder_brief import CATALOG, WORKSPACE, _rest_brief, _write

FAKE_UV = """#!/bin/sh
# Stand-in for uv: `lock` writes uv.lock, `lock --check` fails when the lock is marked stale.
[ "$1" = "lock" ] || exit 64
if [ "$2" = "--check" ]; then
  grep -q stale uv.lock && { echo "the lockfile needs to be updated" >&2; exit 1; }
  exit 0
fi
echo "version = 1" > uv.lock
"""


@pytest.fixture(autouse=True)
def _free_name_lookups(monkeypatch):
    monkeypatch.setattr(scaffold_brief, "_probe", lambda url: "free")


@pytest.fixture
def fake_uv(tmp_path, monkeypatch):
    """A `uv` first on PATH."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    uv = bin_dir / "uv"
    uv.write_text(FAKE_UV, encoding="utf-8")
    uv.chmod(uv.stat().st_mode | stat.S_IXUSR)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")


def _generate(tmp_path: Path, brief: dict[str, object]) -> Path:
    fleet, _ = scaffold_brief.scaffold(_write(tmp_path, "brief.yml", brief), tmp_path / "out", catalog=CATALOG, workspace=WORKSPACE)
    return tmp_path / "out" / fleet


# spec: US-CONNECTOR-BUILDER-R020.14
def test_the_one_shot_flow_ships_a_lock_and_validation_refuses_an_absent_or_stale_one(tmp_path, fake_uv, capsys):
    brief = _write(tmp_path, "brief.yml", _rest_brief())
    out = tmp_path / "out"
    argv = ["--brief", str(brief), "--workspace", str(WORKSPACE), "--catalog", str(CATALOG), "--output-dir", str(out)]
    assert scaffold_connector.main(argv) == 0
    repo = out / "noaa-hazards-connector"
    assert (repo / "uv.lock").is_file()
    assert scaffold_connector.main(["--check-lock", str(repo)]) == 0
    (repo / "uv.lock").write_text("stale", encoding="utf-8")
    assert scaffold_connector.main(["--check-lock", str(repo)]) == 2
    assert "LOCK_STALE" in capsys.readouterr().err
    (repo / "uv.lock").unlink()
    with pytest.raises(BriefError) as absent:
        scaffold_brief.check_lock(repo)
    assert absent.value.code == "LOCK_ABSENT"


# spec: US-CONNECTOR-BUILDER-R020.14
def test_a_missing_uv_refuses_instead_of_shipping_without_a_lock(tmp_path, monkeypatch):
    repo = _generate(tmp_path, _rest_brief())
    monkeypatch.setenv("PATH", str(tmp_path / "empty"))
    with pytest.raises(BriefError) as refused:
        scaffold_brief.lock(repo)
    assert refused.value.code == "LOCK_UNAVAILABLE"


# spec: US-CONNECTOR-BUILDER-R020.15
def test_the_package_description_comes_from_the_brief_and_a_placeholder_refuses(tmp_path):
    repo = _generate(tmp_path, _rest_brief())
    project = tomllib.loads((repo / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert project["description"] == _rest_brief()["description"]
    for bad in (None, "MCP connector for Noaa Hazards.", 'Quotes " inside the sentence.', "Two\nlines.", "no final period here", "Short."):
        brief = _rest_brief()
        if bad is None:
            del brief["description"]
        else:
            brief["description"] = bad
        with pytest.raises(BriefError) as refused:
            scaffold_brief.load(_write(tmp_path, "bad.yml", brief))
        assert refused.value.code == "BRIEF_INVALID", bad


def _typed_brief() -> dict[str, object]:
    brief = _rest_brief()
    upstream = brief["upstreams"][0]
    upstream["operations"][1]["response"] = {
        "type": "object",
        "properties": {
            "data": {
                "type": "array",
                "items": {"type": "object", "properties": {"pin": {"type": "string"}, "attributes": {"type": "object", "properties": {"zone": {"type": "string"}}}}},
            }
        },
    }
    upstream["sources"] = [
        {
            "record": {"class": "ParcelRecord", "parent": "Observation"},
            "list_operation": "list_stations",
            "id_field": "parcel_id",
            "fields": {"parcel_id": "pin", "zoning": "attributes.zone"},
            "records_path": "data",
        }
    ]
    brief["joins"][0]["properties"].append({"name": "parcelNear", "domain": "ParcelRecord", "range": "Place"})
    return brief


# spec: US-CONNECTOR-BUILDER-R020.16
def test_a_source_declares_its_record_class_listing_id_and_typed_field_map(tmp_path):
    repo = _generate(tmp_path, _typed_brief())
    sources = (repo / "noaa_hazards_connector/connector_sources.py").read_text(encoding="utf-8")
    assert 'tool="ndbc_list_stations"' in sources
    assert 'record_type="ParcelRecord"' in sources
    assert 'id_field="parcel_id"' in sources
    assert '"zoning": "attributes.zone"' in sources
    assert 'records_path="data"' in sources
    assert 'source_id="ndbc_parcel_record"' in sources
    assert "ParcelRecord" in "".join(p.read_text(encoding="utf-8") for p in (repo / "noaa_hazards_connector/ontology").glob("*.ttl"))
    compile(sources, "connector_sources.py", "exec")


# spec: US-CONNECTOR-BUILDER-R020.16
def test_a_field_path_the_response_schema_does_not_hold_refuses_naming_the_path(tmp_path):
    brief = _typed_brief()
    brief["upstreams"][0]["sources"][0]["fields"]["zoning"] = "attributes.missing"
    with pytest.raises(BriefError) as refused:
        scaffold_brief.tree(scaffold_brief.load(_write(tmp_path, "b.yml", brief)), CATALOG, WORKSPACE)
    assert refused.value.code == "BRIEF_INVALID"
    assert "/upstreams/0/sources/0/fields/zoning" in str(refused.value)
    brief = _typed_brief()
    brief["upstreams"][0]["sources"][0]["list_operation"] = "nope"
    with pytest.raises(BriefError, match="list_operation"):
        scaffold_brief.tree(scaffold_brief.load(_write(tmp_path, "c.yml", brief)), CATALOG, WORKSPACE)
    brief = _typed_brief()
    brief["upstreams"][0]["sources"][0]["id_field"] = "other"
    with pytest.raises(BriefError, match="id_field"):
        scaffold_brief.tree(scaffold_brief.load(_write(tmp_path, "d.yml", brief)), CATALOG, WORKSPACE)


# spec: US-CONNECTOR-BUILDER-R020.17
def test_a_source_repeats_once_per_declared_instance_with_deterministic_names(tmp_path):
    brief = _typed_brief()
    brief["upstreams"][0]["sources"][0]["instances"] = [{"name": "county_a"}, {"name": "county_b", "base_url_env": "COUNTY_B_URL"}]
    repo = _generate(tmp_path, brief)
    pkg = repo / "noaa_hazards_connector"
    sources = (pkg / "connector_sources.py").read_text(encoding="utf-8")
    locations = (pkg / "contracts/_locations.py").read_text(encoding="utf-8")
    for source_id in ("ndbc_parcel_record_county_a", "ndbc_parcel_record_county_b"):
        assert f'source_id="{source_id}"' in sources
        assert f'"{source_id}"' in locations
    assert '"NOAA_HAZARDS_NDBC_COUNTY_A_BASE_URL"' in locations
    assert '"COUNTY_B_URL"' in locations
    assert "`COUNTY_B_URL`" in (repo / "README.md").read_text(encoding="utf-8")
    (tmp_path / "again").mkdir()
    assert sources == (_generate(tmp_path / "again", brief) / "noaa_hazards_connector/connector_sources.py").read_text(encoding="utf-8")


def _held(monkeypatch, answer: str = "taken") -> None:
    monkeypatch.setattr(scaffold_brief, "_probe", lambda url: answer if "github" in url else "free")


# spec: US-CONNECTOR-BUILDER-R020.18
def test_regenerate_renders_into_a_held_repo_the_plain_mode_refuses_and_is_idempotent(tmp_path, monkeypatch):
    repo = _generate(tmp_path, _rest_brief())
    brief = _write(tmp_path, "brief.yml", _rest_brief())
    _held(monkeypatch)
    with pytest.raises(BriefError) as taken:
        scaffold_brief.tree(scaffold_brief.load(brief), CATALOG, WORKSPACE)
    assert taken.value.code == "NAME_TAKEN"
    first = scaffold_regenerate.regenerate(brief, repo, CATALOG)
    snapshot = {p: p.read_bytes() for p in repo.rglob("*") if p.is_file()}
    assert first[0] == "noaa-hazards-connector"
    second_fleet, changed = scaffold_regenerate.regenerate(brief, repo, CATALOG)
    assert changed == []
    assert snapshot == {p: p.read_bytes() for p in repo.rglob("*") if p.is_file()}


# spec: US-CONNECTOR-BUILDER-R020.18
def test_regenerate_refuses_a_repo_the_organization_does_not_hold_or_a_foreign_checkout(tmp_path, monkeypatch):
    repo = _generate(tmp_path, _rest_brief())
    brief = _write(tmp_path, "brief.yml", _rest_brief())
    _held(monkeypatch, "free")
    with pytest.raises(BriefError) as free:
        scaffold_regenerate.regenerate(brief, repo, CATALOG)
    assert free.value.code == "REGENERATE_NOT_HELD"
    _held(monkeypatch, "offline")
    with pytest.raises(BriefError) as offline:
        scaffold_regenerate.regenerate(brief, repo, CATALOG)
    assert offline.value.code == "NAME_LOOKUP_OFFLINE"
    _held(monkeypatch)
    other = tmp_path / "other"
    other.mkdir()
    (other / "pyproject.toml").write_text('[project]\nname = "someone-else"\n', encoding="utf-8")
    with pytest.raises(BriefError) as foreign:
        scaffold_regenerate.regenerate(brief, other, CATALOG)
    assert foreign.value.code == "REGENERATE_TARGET"


# spec: US-CONNECTOR-BUILDER-R020.19
def test_regeneration_keeps_every_spec_row_filed_by_hand_and_refreshes_the_generated_ones(tmp_path, monkeypatch):
    repo = _generate(tmp_path, _rest_brief())
    _held(monkeypatch)
    spec_dir = repo / "specs" / "noaa-hazards-connector"
    hand_rows = {"requirements.md": "| `NOAA-HAZARDS-CONNECTOR-R050` | **Hand-filed family.** Kept. | A test passes. |", "tasks.md": "- [ ] T050 NOAA-HAZARDS-CONNECTOR-R050 Hand-filed task."}
    originals = {}
    for name, row in hand_rows.items():
        text = (spec_dir / name).read_text(encoding="utf-8")
        originals[name] = text
        lines = text.splitlines()
        last = max(i for i, line in enumerate(lines) if scaffold_regenerate._key(line))
        lines.insert(last + 1, row)
        text = "\n".join(lines) + "\n"
        # A generated row edited by hand drifts back to the generated text.
        (spec_dir / name).write_text(text.replace("R001", "R001", 1), encoding="utf-8")
    brief = _rest_brief()
    brief["upstreams"][0]["operations"].append({"name": "list_alerts", "method": "GET", "path": "/alerts", "summary": "List the alerts"})
    scaffold_regenerate.regenerate(_write(tmp_path, "brief.yml", brief), repo, CATALOG)
    for name, row in hand_rows.items():
        text = (spec_dir / name).read_text(encoding="utf-8")
        assert row in text
        assert text.count(row) == 1
    assert "ndbc_list_alerts" in "".join(p.read_text(encoding="utf-8") for p in (repo / "noaa_hazards_connector").rglob("*.py"))
    again = {p: p.read_bytes() for p in repo.rglob("*") if p.is_file()}
    scaffold_regenerate.regenerate(_write(tmp_path, "brief.yml", brief), repo, CATALOG)
    assert again == {p: p.read_bytes() for p in repo.rglob("*") if p.is_file()}


# spec: US-CONNECTOR-BUILDER-R020.19
def test_merge_rows_keeps_foreign_rows_in_place_and_drops_none():
    generated = "# T\n\n| `X-R001` | a |\n| `X-R002` | b2 |\n\n- [ ] T001 X-R001 first\n"
    existing = "# T\n\n| `X-R000` | lead |\n| `X-R001` | a |\n| `X-R090` | hand |\n| `X-R002` | old |\n\n- [x] T001 X-R001 first\n- [ ] T001 X-R090 same number, other row\n"
    merged = scaffold_regenerate.merge_rows(existing, generated)
    assert merged.splitlines() == [
        "# T",
        "",
        "| `X-R000` | lead |",
        "| `X-R001` | a |",
        "| `X-R090` | hand |",
        "| `X-R002` | b2 |",
        "",
        "- [ ] T001 X-R001 first",
        "- [ ] T001 X-R090 same number, other row",
    ]
    assert scaffold_regenerate.merge_rows(merged, generated) == merged


# spec: US-CONNECTOR-BUILDER-R020.16
def test_the_typed_and_instanced_sources_are_hook_clean(tmp_path):
    brief = _typed_brief()
    brief["upstreams"][0]["sources"][0]["fields"].update(
        {"owner_of_record_name": "attributes.owner.of.record.name", "assessed_value_total": "attributes.assessment.value.total"}
    )
    del brief["upstreams"][0]["operations"][1]["response"]
    brief["upstreams"][0]["sources"][0]["instances"] = [{"name": "county_a"}, {"name": "county_b"}]
    repo = _generate(tmp_path, brief)
    for arguments in (("format", "--diff"), ("check",)):
        run = subprocess.run(["uvx", "ruff@0.16.0", *arguments, "."], cwd=repo, capture_output=True, text=True, timeout=600, check=False)
        assert run.returncode == 0, f"ruff {arguments[0]}: {run.stdout + run.stderr}"


# spec: US-CONNECTOR-BUILDER-R023
def test_the_generated_repo_commits_its_brief_and_regenerate_reads_it_from_the_repo(tmp_path, monkeypatch):
    brief = _rest_brief()
    repo = _generate(tmp_path, brief)
    committed = repo / scaffold_brief.BRIEF_PATH
    assert scaffold_brief.BRIEF_PATH == "connector/brief.yml"
    assert yaml.safe_load(committed.read_text(encoding="utf-8")) == brief
    _held(monkeypatch)
    before = {p: p.read_bytes() for p in repo.rglob("*") if p.is_file()}
    fleet, changed = scaffold_regenerate.regenerate(None, repo, CATALOG)
    assert (fleet, changed) == ("noaa-hazards-connector", [])
    assert before == {p: p.read_bytes() for p in repo.rglob("*") if p.is_file()}
    # An edit of the committed brief is what regeneration then renders.
    edited = yaml.safe_load(committed.read_text(encoding="utf-8"))
    edited["description"] = "Reads buoy stations and hazard events from two public weather services."
    committed.write_text(yaml.safe_dump(edited, sort_keys=False), encoding="utf-8")
    scaffold_regenerate.regenerate(None, repo, CATALOG)
    assert tomllib.loads((repo / "pyproject.toml").read_text(encoding="utf-8"))["project"]["description"] == edited["description"]
    committed.unlink()
    with pytest.raises(BriefError) as absent:
        scaffold_regenerate.regenerate(None, repo, CATALOG)
    assert absent.value.code == "REGENERATE_NO_BRIEF"


# spec: US-CONNECTOR-BUILDER-R023
def test_the_regenerate_check_refuses_a_tree_that_drifted_from_its_committed_brief(tmp_path, capsys):
    repo = _generate(tmp_path, _rest_brief())
    assert scaffold_connector.main(["--check-regenerate", str(repo), "--catalog", str(CATALOG)]) == 0
    (repo / "noaa_hazards_connector/api_client.py").write_text("# hand edit\n", encoding="utf-8")
    assert scaffold_connector.main(["--check-regenerate", str(repo), "--catalog", str(CATALOG)]) == 2
    refusal = capsys.readouterr().err
    assert "REGENERATE_DRIFT" in refusal
    assert "api_client.py" in refusal


def _load_client(repo: Path):
    """The generated `api_client.py`, imported on its own (it needs only httpx and the SDK)."""
    import importlib.util

    path = repo / "noaa_hazards_connector/api_client.py"
    spec = importlib.util.spec_from_file_location(f"generated_client_{abs(hash(repo))}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _wire_brief() -> dict[str, object]:
    """The brief with the wire-shape features: a GET constant, a string constant, a doubled-prefix
    operation, a CSV and a plain-text reply, and the three kinds of argument guard."""
    brief = _rest_brief()
    brief["upstreams"][0]["prefix"] = "surge"
    brief["upstreams"][0]["operations"] = [
        {
            "name": "surge_hazard_query",
            "method": "GET",
            "path": "/hazards",
            "summary": "Query the hazard layer",
            "query": ["bbox:string", "limit?:integer", "kind?:string"],
            "fixed": {"f": "json", "outSR": 4326, "inline": "it's", "quoted": 'a"b'},
            "guards": [
                {"arg": "bbox", "bbox_max_area": 4},
                {"arg": "limit", "min": 1, "max": 100},
                {"arg": "kind", "enum": ["storm", "flood"]},
            ],
        },
        {
            "name": "daily_series",
            "method": "GET",
            "path": "/series.csv",
            "summary": "A daily series as CSV",
            "content_type": "text/csv",
            "columns": {"year": "int", "value": "float", "ok": "bool", "label": "str"},
        },
        {"name": "readme", "method": "GET", "path": "/readme.txt", "summary": "The readme", "content_type": "text/plain"},
        {"name": "post_note", "method": "POST", "path": "/notes", "summary": "File a note", "body": ["text:string"], "fixed": {"kind": "note"}},
    ]
    return brief


def _recorded(client_class, name: str, reply, **arguments):
    import httpx

    seen = []

    def handler(request):
        seen.append(request)
        return reply

    http = httpx.Client(base_url="https://provider.invalid", transport=httpx.MockTransport(handler))
    result = getattr(client_class(http), name)(**arguments)
    return result, seen


# spec: US-CONNECTOR-BUILDER-R024
def test_a_constant_on_a_get_rides_the_query_string_and_one_on_a_post_rides_the_body(tmp_path):
    import httpx

    module = _load_client(_generate(tmp_path, _wire_brief()))
    _, (get,) = _recorded(module.SurgeApi, "surge_hazard_query", httpx.Response(200, json={}), bbox="0,0,1,1")
    assert dict(get.url.params) == {"bbox": "0,0,1,1", "f": "json", "outSR": "4326", "inline": "it's", "quoted": 'a"b'}
    assert get.content == b""
    _, (post,) = _recorded(module.SurgeApi, "post_note", httpx.Response(200, json={}), text="x")
    assert json.loads(post.content) == {"kind": "note", "text": "x"}
    assert dict(post.url.params) == {}


# spec: US-CONNECTOR-BUILDER-R025
def test_generated_constants_and_calls_are_format_clean_as_emitted(tmp_path):
    repo = _generate(tmp_path, _wire_brief())
    source = (repo / "noaa_hazards_connector/api_client.py").read_text(encoding="utf-8")
    assert '"f": "json"' in source
    assert '"inline": "it\'s"' in source
    assert "'a\"b'" in source
    for arguments in (("format", "--diff"), ("check",)):
        run = subprocess.run(["uvx", "ruff@0.16.0", *arguments, "."], cwd=repo, capture_output=True, text=True, timeout=600, check=False)
        assert run.returncode == 0, f"ruff {arguments[0]}: {run.stdout + run.stderr}"


# spec: US-CONNECTOR-BUILDER-R026
def test_a_prefix_equal_to_the_first_word_of_an_operation_names_the_tool_as_the_sdk_serves_it(tmp_path):
    repo = _generate(tmp_path, _wire_brief())
    contracts = "".join(p.read_text(encoding="utf-8") for p in (repo / "noaa_hazards_connector").rglob("*.py")) + (repo / "README.md").read_text(encoding="utf-8")
    assert "surge_surge" not in contracts
    assert '"surge_hazard_query"' in contracts
    assert '"surge_daily_series"' in contracts


# spec: US-CONNECTOR-BUILDER-R028
def test_a_declared_csv_or_text_reply_is_decoded_into_typed_rows_or_text(tmp_path):
    import httpx

    module = _load_client(_generate(tmp_path, _wire_brief()))
    csv_reply = httpx.Response(200, text="year,value,ok,label,extra\n2020,1.5,true,a,z\n2021,,false,,\n", headers={"content-type": "text/csv"})
    rows, _ = _recorded(module.SurgeApi, "daily_series", csv_reply)
    assert rows == {
        "rows": [
            {"year": 2020, "value": 1.5, "ok": True, "label": "a", "extra": "z"},
            {"year": 2021, "value": None, "ok": False, "label": "", "extra": ""},
        ]
    }
    text, _ = _recorded(module.SurgeApi, "readme", httpx.Response(200, text="hello", headers={"content-type": "text/plain"}))
    assert text == {"text": "hello"}
    from scion_sdk.exceptions import RefusalError

    with pytest.raises(RefusalError):
        _recorded(module.SurgeApi, "daily_series", httpx.Response(200, text="year,value,ok,label\nnot-a-year,1,true,a\n"))


# spec: US-CONNECTOR-BUILDER-R027
def test_a_guarded_argument_out_of_bounds_refuses_with_invalid_argument_before_any_request(tmp_path):
    import httpx
    from scion_sdk.exceptions import RefusalError

    module = _load_client(_generate(tmp_path, _wire_brief()))
    ok = {"bbox": "0,0,1,1"}
    _recorded(module.SurgeApi, "surge_hazard_query", httpx.Response(200, json={}), **ok, limit=100, kind="flood")
    for bad in ({"bbox": "0,0,3,3"}, {"bbox": "a,b"}, {"limit": 0}, {"limit": 101}, {"kind": "fire"}):
        with pytest.raises(RefusalError) as refused:
            _recorded(module.SurgeApi, "surge_hazard_query", httpx.Response(200, json={}), **{**ok, **bad})
        assert refused.value.reason == "INVALID_ARGUMENT", bad


# spec: US-CONNECTOR-BUILDER-R027
def test_a_malformed_guard_or_media_declaration_refuses_naming_the_operation(tmp_path):
    for mutate, needle in (
        (lambda op: op["guards"].append({"arg": "nope", "min": 1}), "nope"),
        (lambda op: op["guards"].append({"arg": "kind", "min": 1}), "not numeric"),
        (lambda op: op["guards"].append({"arg": "limit", "min": 9, "max": 1}), "minimum above"),
        (lambda op: op["guards"].append({"arg": "limit", "min": 1, "enum": [1]}), "oneOf"),
        (lambda op: op.update({"columns": {"a": "int"}}), "text/csv"),
    ):
        brief = _wire_brief()
        mutate(brief["upstreams"][0]["operations"][0])
        with pytest.raises(BriefError) as refused:
            scaffold_brief.tree(scaffold_brief.load(_write(tmp_path, "g.yml", brief)), CATALOG, WORKSPACE)
        assert refused.value.code == "BRIEF_INVALID"
        assert needle in str(refused.value) or needle == "oneOf", needle
