"""Exercise Docker Hub publication with local Bash stand-ins and no credentials."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
SHA = "abcdef0123456789" * 2 + "abcdef01"
IMAGE = "blandskron/kronplan"
SCRIPT = ROOT / ".github/scripts/publish-image.sh"


def test_publish_is_gated_and_reuses_verified_image():
    workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf8")
    before, job = workflow.split("\n  publish:\n")
    assert "DOCKERHUB_TOKEN" not in before
    assert "needs: [ci-ok, docker]" in job
    assert "github.event_name == 'push'" in job
    assert "github.ref == 'refs/heads/main'" in job
    assert "github.repository == 'Blandskron/KronPlan'" in job
    assert "steps.delivery.outputs.artifact-id" in before
    assert "needs.docker.outputs.artifact-id" in job
    assert job.index("verify-image.sh") < job.index("DOCKERHUB_TOKEN")
    assert job.index("DOCKERHUB_TOKEN") < job.index("publish-image.sh")
    assert "docker build" not in job


@pytest.mark.parametrize(
    ("event", "ref", "head", "commit", "failed", "expected"),
    [
        ("push", "heads/main", SHA, SHA, False, ["sha-" + SHA[:12], "latest"]),
        ("push", "heads/main", "b" * 40, SHA, False, ["sha-" + SHA[:12]]),
        ("pull_request", "heads/main", SHA, SHA, True, []),
        ("push", "heads/develop", SHA, SHA, True, []),
        ("push", "tags/v1.2.3", SHA, SHA, True, []),
        ("push", "heads/main", SHA, "c" * 40, True, []),
        ("push", "heads/main", "invalid", SHA, True, ["sha-" + SHA[:12]]),
    ],
)
def test_publication(tmp_path, event, ref, head, commit, failed, expected):
    bash = "bash"
    if os.name == "nt":
        git = Path(shutil.which("git"))
        bash = str(next(d / "bin/bash.exe" for d in git.parents if (d / "bin/bash.exe").exists()))
    package = tmp_path / "delivery"
    package.mkdir()
    (package / "commit.sha").write_text(commit)
    (package / "image.id").write_text("sha256:" + "1" * 64)
    # Bash functions take precedence over any installed Docker and GitHub clients.
    result = subprocess.run(
        [
            bash,
            "--noprofile",
            "--norc",
            "-c",
            """
docker() { echo "$*"; }
gh() { echo "$TEST_HEAD"; }
"""
            + SCRIPT.read_text(encoding="utf8"),
        ],
        env={
            **os.environ,
            "GITHUB_REPOSITORY": "Blandskron/KronPlan",
            "GITHUB_REF": "refs/" + ref,
            "GITHUB_EVENT_NAME": event,
            "GITHUB_SHA": SHA,
            "GITHUB_STEP_SUMMARY": "summary.md",
            "TEST_HEAD": head,
        },
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert bool(result.returncode) == failed, result.stderr
    assert result.stdout.splitlines() == [
        command
        for tag in expected
        for command in (f"tag sha256:{'1' * 64} {IMAGE}:{tag}", f"push {IMAGE}:{tag}")
    ]
