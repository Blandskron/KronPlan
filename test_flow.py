import runpy
import subprocess
from pathlib import Path

import pytest

policy = runpy.run_path(str(Path(__file__).parent / ".github/scripts/flow.py"))


@pytest.mark.parametrize(
    "base,head,internal,expected",
    [
        ("develop", "docs/kp-01-contrato", True, True),
        ("develop", "ci/kp-10-bases", True, True),
        ("develop", "fix/42-login", False, True),
        ("develop", "feature/no-id", True, False),
        ("develop", "main", True, True),
        ("develop", "main", False, False),
        ("main", "develop", True, True),
        ("main", "develop", False, False),
        ("main", "fix/42-login", True, False),
    ],
)
def test_route(base, head, internal, expected):
    assert policy["allowed"](base, head, internal) is expected


@pytest.mark.parametrize(
    "base,head,internal,expected",
    [
        ("develop", "feature/kp-51-limites", True, True),
        ("develop", "fix/42-login", True, True),
        ("develop", "fix/42-login", False, False),
        ("develop", "main", True, False),
        ("develop", "develop", True, False),
        ("main", "develop", True, False),
        ("main", "fix/42-login", True, False),
        ("develop", "feature/no-id", True, False),
        ("develop", "dependabot/pip/tzdata-2026.6", True, False),
    ],
)
def test_cleanup_only_reaches_temporary_branches(base, head, internal, expected):
    assert policy["cleanup_allowed"](base, head, internal) is expected


def test_release_provenance(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def git(*args):
        subprocess.run(["git", *args], check=True)

    git("init", "-b", "main")
    git("config", "user.email", "test@example.invalid")
    git("config", "user.name", "Test")
    git("config", "commit.gpgsign", "false")
    git("config", "tag.gpgsign", "false")
    git("commit", "--allow-empty", "-m", "base")
    git("switch", "-c", "develop")
    git("commit", "--allow-empty", "-m", "work")
    git("tag", "-a", "v1.0.1", "-m", "wrong branch")
    git("switch", "main")
    git("merge", "--no-ff", "develop", "-m", "promotion")
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    check = policy["release_allowed"]
    assert not check("refs/tags/v1.0.1")
    git("tag", "light")
    assert not check("refs/tags/light")
    git("tag", "-a", "approved", "-m", "release")
    assert check("refs/tags/approved")
    git("switch", "develop")
    assert not check("refs/tags/v1.0.1")
