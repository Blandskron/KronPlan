"""Exercise the G4 run alignment with a Bash stand-in for gh and no credentials."""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
SHA = "abcdef0123456789" * 2 + "abcdef01"
SCRIPT = ROOT / ".github/scripts/sync-g4.sh"
RUNS = [
    {"id": 1, "run_attempt": 1, "conclusion": "failure"},
    {"id": 2, "run_attempt": 1, "conclusion": "cancelled"},
    {"id": 3, "run_attempt": 1, "conclusion": "success"},
    {"id": 4, "run_attempt": 3, "conclusion": "failure"},
    {"id": 5, "run_attempt": 1, "conclusion": "skipped"},
    {"id": 9, "run_attempt": 1, "conclusion": "failure"},
]


def test_workflow_never_cancels_and_reads_gate_from_base():
    workflow = (ROOT / ".github/workflows/review.yml").read_text(encoding="utf8")
    assert "cancel-in-progress" not in workflow
    assert "ref: ${{ github.event.pull_request.base.ref }}" in workflow
    assert "hashFiles('.github/scripts/sync-g4.sh') != ''" in workflow
    assert "PR_NUMBER: ${{ github.event.pull_request.number }}" in workflow
    assert "actions: write" in workflow
    sync = "run: bash .github/scripts/sync-g4.sh"
    assert workflow.index("gates.py review") < workflow.index(sync)
    assert "continue-on-error: true" in workflow


def run(tmp_path, outcome, sha=SHA, run_id="9"):
    bash = "bash"
    if os.name == "nt":
        git = Path(shutil.which("git"))
        bash = str(next(d / "bin/bash.exe" for d in git.parents if (d / "bin/bash.exe").exists()))
    # The stub applies the script's own jq filter to canned runs and records reruns.
    runs = [dict(r, pull_requests=[{"number": 61}]) for r in RUNS]
    runs.append(dict(RUNS[0], id=6, pull_requests=[{"number": 99}]))
    payload = json.dumps({"workflow_runs": runs})
    stub = f"""
gh() {{
    case "$*" in
        *"/rerun") echo "$*" >> calls.log ;;
        *"/runs?"*)
            local filter="${{@: -1}}"
            echo '{payload}' | jq -r "$filter" ;;
    esac
}}
"""
    result = subprocess.run(
        [bash, "--noprofile", "--norc", "-c", stub + SCRIPT.read_text(encoding="utf8")],
        env={
            **os.environ,
            "GITHUB_REPOSITORY": "Blandskron/KronPlan",
            "HEAD_SHA": sha,
            "PR_NUMBER": "61",
            "RUN_ID": run_id,
            "OUTCOME": outcome,
        },
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    log = tmp_path / "calls.log"
    calls = log.read_text().splitlines() if log.exists() else []
    return result.returncode, sorted(int(c.split("/")[-2]) for c in calls)


@pytest.mark.skipif(not shutil.which("jq"), reason="jq no disponible")
@pytest.mark.parametrize(
    ("outcome", "reruns"),
    [
        ("success", [1, 2]),
        ("failure", [3]),
    ],
)
def test_sync_reruns_only_runs_that_disagree(tmp_path, outcome, reruns):
    code, calls = run(tmp_path, outcome)
    assert code == 0
    assert calls == reruns


@pytest.mark.parametrize(("sha", "run_id"), [("invalid", "9"), (SHA, "9; rm")])
def test_sync_rejects_invalid_input(tmp_path, sha, run_id):
    code, calls = run(tmp_path, "success", sha, run_id)
    assert code != 0
    assert calls == []
