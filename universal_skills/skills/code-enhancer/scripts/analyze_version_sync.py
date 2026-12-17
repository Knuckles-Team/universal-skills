#!/usr/bin/env python3
"""FR-015: Version Synchronization Analysis for code-enhancer skill.

Asks `autoversioner check` whether every place that carries the version of
a target repository agrees with its one source, to prevent version drift.

CONCEPT:CE-022 — Version Synchronization
"""

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path


def _score_to_grade(score: int) -> str:
    """Convert 0-100 score to letter grade."""
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


def _command() -> list[str]:
    if importlib.util.find_spec("autoversioner"):
        return [sys.executable, "-m", "autoversioner"]
    found = shutil.which("autoversioner")
    return [found] if found else []


def _report(score: int, findings: list[str], justifications: list[dict], details: dict) -> dict:
    return {
        "domain": "Version Sync Analysis",
        "score": score,
        "grade": _score_to_grade(score),
        "findings": findings,
        "justifications": justifications,
        "details": details,
    }


def analyze_version_sync(root_dir: str = ".") -> dict:
    root = Path(root_dir).resolve()
    command = _command()
    if not command:
        return _report(
            0,
            ["autoversioner is not installed, so the version places were not checked."],
            [{"criterion": "autoversioner_available", "points": 0, "evidence": str(root), "reasoning": "Install autoversioner to run this check."}],
            {"tracked_files": [], "drifted_files": []},
        )
    done = subprocess.run([*command, "check", "--json", "--root", str(root)], capture_output=True, text=True, check=False)
    try:
        result = json.loads(done.stdout)
    except json.JSONDecodeError:
        return _report(0, [f"autoversioner printed no JSON (exit {done.returncode})."], [], {"tracked_files": [], "drifted_files": []})
    if "error" in result:
        error = result["error"]
        if error.get("code") == "no-source":
            return _report(
                100,
                ["No version source found. Skipping version sync analysis."],
                [{"criterion": "version_source", "points": 100, "evidence": str(root), "reasoning": "The project declares no version."}],
                {"tracked_files": [], "drifted_files": []},
            )
        return _report(0, [f"autoversioner refused: {error.get('code')}: {error.get('message')}"], [], {"tracked_files": [], "drifted_files": []})
    tracked = [entry["place"]["path"] for entry in result["places"]]
    drifted = [entry["place"]["path"] for entry in result["places"] if not entry["ok"]]
    details = {"tracked_files": tracked, "drifted_files": drifted}
    justifications = [
        {"criterion": "current_version_defined", "points": 30, "evidence": result["version"], "reasoning": f"The one source says {result['version']}"},
        {"criterion": "files_tracked", "points": 30, "evidence": f"{len(tracked)} places", "reasoning": f"{len(tracked)} places carry the version"},
    ]
    if drifted:
        findings = [f"{len(drifted)} place(s) disagree with version '{result['version']}':", *(f"  - {path}" for path in drifted[:5])]
        if len(drifted) > 5:
            findings.append(f"  ... and {len(drifted) - 5} more.")
        justifications.append({"criterion": "version_drift_check", "points": 0, "evidence": f"{len(drifted)} places disagree", "reasoning": "; ".join(result["problems"][:3])})
        return _report(60, findings, justifications, details)
    justifications.append({"criterion": "version_drift_check", "points": 40, "evidence": "0 drifted places", "reasoning": "Every place agrees with the source"})
    return _report(100, [f"All {len(tracked)} places agree on version '{result['version']}'."], justifications, details)


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    print(json.dumps(analyze_version_sync(target), indent=2))
