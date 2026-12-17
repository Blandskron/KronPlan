"""Exercise post-merge branch cleanup with a Bash stand-in for gh and no credentials."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
SHA = "abcdef0123456789" * 2 + "abcdef01"
SCRIPT = ROOT / ".github/scripts/delete-branch.sh"
DELETE = "api -X DELETE repos/Blandskron/KronPlan/git/refs/heads/feature/kp-51-limites"


def test_workflow_only_runs_merged_develop_prs_through_policy():
    workflow = (ROOT / ".github/workflows/cleanup.yml").read_text(encoding="utf8")
    assert "types: [closed]\n    branches: [develop]\n" in workflow
    assert "if: github.event.pull_request.merged" in workflow
    assert "ref: ${{ github.event.pull_request.base.ref }}" in workflow
    assert workflow.index("flow.py cleanup") < workflow.index("delete-branch.sh")


def run(tmp_path, ref, sha, current, dependents):
    bash = "bash"
    if os.name == "nt":
        git = Path(shutil.which("git"))
        bash = str(next(d / "bin/bash.exe" for d in git.parents if (d / "bin/bash.exe").exists()))
    # The function shadows any installed GitHub client and records each call.
    stub = """
gh() {
    echo "$*" >> calls.log
    case "$*" in
        "api repos/"*) [ -n "$TEST_CURRENT" ] && echo "$TEST_CURRENT" || return 1 ;;
        "pr list"*) echo "$TEST_DEPENDENTS" ;;
    esac
}
"""
    result = subprocess.run(
        [bash, "--noprofile", "--norc", "-c", stub + SCRIPT.read_text(encoding="utf8")],
        env={
            **os.environ,
            "GITHUB_REPOSITORY": "Blandskron/KronPlan",
            "HEAD_REF": ref,
            "HEAD_SHA": sha,
            "TEST_CURRENT": current,
            "TEST_DEPENDENTS": dependents,
        },
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    log = tmp_path / "calls.log"
    calls = log.read_text().splitlines() if log.exists() else []
    return result.returncode, calls


@pytest.mark.parametrize(
    ("ref", "sha", "current", "dependents", "failed", "deleted"),
    [
        ("feature/kp-51-limites", SHA, SHA, "0", False, True),
        ("feature/kp-51-limites", SHA, "b" * 40, "0", False, False),
        ("feature/kp-51-limites", SHA, "", "0", False, False),
        ("feature/kp-51-limites", SHA, SHA, "1", False, False),
        ("feature/kp-51-limites", "invalid", SHA, "0", True, False),
        ("develop", SHA, SHA, "0", True, False),
        ("main", SHA, SHA, "0", True, False),
    ],
)
def test_cleanup(tmp_path, ref, sha, current, dependents, failed, deleted):
    code, calls = run(tmp_path, ref, sha, current, dependents)
    assert bool(code) == failed
    assert (DELETE in calls) is deleted
    if failed:
        assert calls == []
