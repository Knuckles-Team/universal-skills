"""Golden-file tests for the requests -> SDK governed client codemod (sdk_centralize.py)."""

import filecmp
import sys
from pathlib import Path

import os

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "universal_skills/skills/connector-builder/scripts"
sys.path.insert(0, str(SCRIPTS))
import sdk_centralize  # noqa: E402

FIXTURES = Path(__file__).parent / "fixtures/sdk_centralize"
AUTO = ["caddy-mcp", "lgtm-mcp", "mattermost-mcp"]
EXCEPTIONS = {"ciso-assistant-api": "retry-loop", "owncast-agent": "catches-requests-errors"}


@pytest.fixture(autouse=True)
def isolated_git_environment(monkeypatch):
    """Fixture repositories must never inherit the invoking commit hook's index."""
    import os
    import subprocess

    names = subprocess.check_output(["git", "rev-parse", "--local-env-vars"], text=True).splitlines()
    for name in names:
        if name in os.environ:
            monkeypatch.delenv(name)


def _tree(root: Path) -> dict[str, bytes]:
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file() and "__pycache__" not in p.parts}


def _materialize(src: Path, dest: Path) -> None:
    """Copy a fixture tree, restoring ``*.py.fixture`` to ``*.py`` (hooks and pytest never see fixture code)."""
    for p in src.rglob("*"):
        if p.is_file():
            out = dest / p.relative_to(src)
            out.parent.mkdir(parents=True, exist_ok=True)
            out = out.with_name(out.name.removesuffix(".fixture"))
            out.write_bytes(p.read_bytes())


@pytest.mark.parametrize("name", AUTO)
def test_auto_matches_golden_after_tree(name, tmp_path):
    work = tmp_path / name
    _materialize(FIXTURES / name / "before", work)
    result = sdk_centralize.run(work, apply=True, sdk_version="0.3.12")
    assert result.verdict == "AUTO"
    golden = tmp_path / "golden"
    _materialize(FIXTURES / name / "after", golden)
    assert _tree(work) == _tree(golden)


@pytest.mark.parametrize("name", AUTO)
def test_dry_run_writes_nothing_and_apply_is_idempotent(name, tmp_path):
    work = tmp_path / name
    _materialize(FIXTURES / name / "before", work)
    before = _tree(work)
    dry = sdk_centralize.run(work, apply=False, sdk_version="0.3.12")
    assert dry.verdict == "AUTO" and _tree(work) == before
    sdk_centralize.run(work, apply=True, sdk_version="0.3.12")
    once = _tree(work)
    again = sdk_centralize.run(work, apply=True, sdk_version="0.3.12")
    assert again.applied == [] and _tree(work) == once


@pytest.mark.parametrize(("name", "code"), sorted(EXCEPTIONS.items()))
def test_exception_repos_are_classified_and_unchanged(name, code, tmp_path):
    work = tmp_path / name
    _materialize(FIXTURES / name / "before", work)
    before = _tree(work)
    result = sdk_centralize.run(work, apply=True, sdk_version="0.3.12")
    assert result.verdict == "EXCEPTION"
    assert any(r.startswith(code) for r in result.reasons)
    assert _tree(work) == before


def test_generated_client_has_governed_shape(tmp_path):
    work = tmp_path / "x"
    _materialize(FIXTURES / "lgtm-mcp" / "before", work)
    sdk_centralize.run(work, apply=True, sdk_version="0.3.12")
    text = (work / "lgtm_mcp/api/api_client_base.py").read_text()
    assert "requests" not in text and "build_http_client" in text and "BearerAuth(token)" in text
    spec = (work / "specs/sdk-centralization/requirements.md").read_text()
    assert "CONN-LGTM-MCP-SDK-CENTRALIZATION-R001" in spec and "SCION-CENTRALIZED-CAPABILITIES-R001" in spec
    assert not filecmp.cmp(work / "pyproject.toml", FIXTURES / "lgtm-mcp/before/pyproject.toml", shallow=False)


def test_bump_skips_already_tagged_versions(tmp_path, monkeypatch):
    """The bump asks autoversioner for the version, skips tagged versions and sets the first free one."""
    import subprocess
    import sys

    repo = tmp_path / "r"
    repo.mkdir()
    (repo / "pyproject.toml").write_text('[project]\nname = "pkg"\nversion = "1.2.3"\n')
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    # A stand-in for the installed command: `show --json` prints the version, `set X` rewrites it.
    fake = bin_dir / "autoversioner"
    fake.write_text(
        f"#!{sys.executable}\n"
        "import json, pathlib, re, sys\n"
        "args = sys.argv[1:]\n"
        "root = pathlib.Path(args[args.index('--root') + 1])\n"
        "path = root / 'pyproject.toml'\n"
        "if args[0] == 'show':\n"
        "    print(json.dumps({'version': re.search(r'version = \"(.+)\"', path.read_text())[1]}))\n"
        "else:\n"
        "    path.write_text(re.sub(r'version = \".+\"', f'version = \"{args[1]}\"', path.read_text()))\n"
    )
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}:{os.environ['PATH']}")
    monkeypatch.setattr(sdk_centralize.importlib.util, "find_spec", lambda name: None)
    for cmd in (["init", "-q"], ["add", "."], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"], ["tag", "v1.2.4"]):
        subprocess.run(["git", "-C", str(repo), *cmd], check=True)
    res = sdk_centralize.Result("r")
    sdk_centralize.bump_patch(repo, res, apply=True)
    assert 'version = "1.2.5"' in (repo / "pyproject.toml").read_text()


@pytest.mark.parametrize("distribution", ["scion-sdk", "scion-sdk"])
def test_sdk_alias_migration_preserves_constraints_and_extras(distribution, tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        f'[project]\nname = "connector"\ndependencies = ["{distribution}[mcp]>=0.3.11,<1.0.0"]\n'
    )
    sdk_centralize.edit_pyproject(tmp_path, "0.3.12", True, True, sdk_centralize.Result("connector"), True)
    assert '"scion-sdk[mcp]>=0.3.12,<1.0.0"' in (tmp_path / "pyproject.toml").read_text()


def test_sdk_alias_collision_is_refused_without_writes(tmp_path):
    path = tmp_path / "pyproject.toml"
    source = '[project]\nname = "connector"\ndependencies = ["scion-sdk>=0.3.11", "scion-sdk>=0.3.11"]\n'
    path.write_text(source)
    with pytest.raises(sdk_centralize.PatternException, match="ambiguous-sdk-dependencies"):
        sdk_centralize.edit_pyproject(tmp_path, "0.3.12", True, True, sdk_centralize.Result("connector"), True)
    assert path.read_text() == source


@pytest.mark.parametrize("dependencies, valid", [
    (["scion-sdk[mcp]>=0.5.1,<0.6"], True),
    (["scion-sdk[mcp]>=0.5.1,<0.6"], True),
    (["scion-sdk>=0.5.1", "scion-sdk>=0.5.1"], False),
    (["scion-sdk>=0.5.1", "meristem>=0.5.1"], False),
    (["scion-sdk>=0.5.1", "medulla[full]>=0.5.1"], False),
])
def test_connector_contract_distribution_aliases(dependencies, valid, tmp_path):
    import check_connector_contract

    (tmp_path / "connector").mkdir()
    (tmp_path / "pyproject.toml").write_text(f'[project]\ndependencies = {dependencies!r}\n')
    assert (not check_connector_contract.check_project(tmp_path, "connector")) is valid


@pytest.mark.parametrize("distribution", ["agent-utilities", "meristem"])
def test_legacy_connector_codemod_accepts_harness_alias(distribution, tmp_path):
    import connector_codemod

    path = tmp_path / "pyproject.toml"
    path.write_text(f'[project]\ndependencies = ["{distribution}[all]>=0.5.0"]\n')
    connector_codemod.process_pyproject(path, [], False)
    assert '"scion-sdk[mcp]>=0.3.11,<1.0.0"' in path.read_text()
