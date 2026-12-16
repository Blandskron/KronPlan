"""BLK-ENG-001 A.1. Local Git fixtures only. No real approvals or remote writes."""

import json
import os
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
FLOW = runpy.run_path(str(ROOT / ".github/scripts/flow.py"))
GATES = runpy.run_path(str(ROOT / ".github/scripts/gates.py"))
TRAILER = "Co-authored-by: Codex <codex@openai.com>"
WORK = "fix/kp-99-sample"


@pytest.fixture
def isolated_git():
    # Keep empty Git config values intact in the parent process on Windows.
    return {
        **{key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_ALLOW_PROTOCOL": "file",
    }


@pytest.fixture
def repo(tmp_path, monkeypatch, isolated_git):
    monkeypatch.chdir(tmp_path)

    def git(*args):
        return subprocess.check_output(
            ["git", *args], cwd=tmp_path, encoding="utf-8", env=isolated_git
        ).strip()

    git("init", "-b", "main")
    git("config", "user.name", "Fixture")
    git("config", "user.email", "fixture@example.invalid")
    git("commit", "--allow-empty", "-m", "chore: base")
    git("branch", "develop")
    git("update-ref", "refs/remotes/origin/develop", "develop")
    return git


def test_a01_clean_clone_and_reinstall(tmp_path, isolated_git):
    clone = tmp_path / "clean"
    subprocess.run(
        ["git", "clone", "--no-hardlinks", "--quiet", str(ROOT), str(clone)],
        check=True,
        env=isolated_git,
    )
    manifest = clone / "docs/engineering/skills-manifest.json"
    original = manifest.read_bytes()
    entries = json.loads(original)["skills"]
    paths = sorted((clone / ".agents/skills").glob("blandskron-git-*/SKILL.md"))
    assert len(paths) == 12
    assert {p.relative_to(clone).as_posix() for p in paths} == {item["path"] for item in entries}
    assert not list(clone.rglob("*GitFlow*.pdf"))
    # The versioned directory is the distribution. Reinstall from this clone's HEAD.
    assert paths[0].resolve().is_relative_to(clone.resolve())
    paths[0].write_text("damaged")
    for _ in range(2):
        subprocess.run(
            ["git", "restore", "--source=HEAD", "--", ".agents/skills/blandskron-git-*/SKILL.md"],
            cwd=clone,
            env=isolated_git,
            check=True,
        )
        subprocess.run(
            [sys.executable, "test_skills_manifest.py", "--write"], cwd=clone, check=True
        )
        assert manifest.read_bytes() == original
        assert not subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=clone, env=isolated_git
        )


def test_a02_bootstrap_preserves_divergence(repo):
    repo("switch", "develop")
    repo("commit", "--allow-empty", "-m", "feat: pending")
    pending = repo("rev-parse", "HEAD")
    repo("switch", "main")
    repo("commit", "--allow-empty", "-m", "fix: shipped")
    assert repo("rev-list", "--left-right", "--count", "main...develop") == "1\t1"
    assert repo("rev-parse", "develop") == pending


def test_a02_workflow_and_commits(repo):
    repo("switch", "-c", WORK, "origin/develop")
    assert repo("rev-parse", "HEAD") == repo("rev-parse", "origin/develop")
    Path("other").write_text("unrelated")
    Path("fix").write_text("patch")
    repo("add", "--", "fix")
    assert repo("diff", "--cached", "--name-only") == "fix"
    repo("commit", "-m", "fix: sample", "-m", TRAILER)
    assert repo("status", "--porcelain") == "?? other"
    assert repo("log", "-1", "--format=%(trailers:key=Co-authored-by)") == TRAILER
    pr = {"head": {"ref": WORK}, "title": "fix: sample (KP-99)", "user": {"login": "owner"}}
    assert FLOW["allowed"]("develop", WORK, True)
    GATES["identity"](pr, [repo("log", "-1", "--format=%an%n%ae%n%s").splitlines()])
    assert not FLOW["allowed"]("main", WORK, True)
    assert not FLOW["allowed"]("main", "develop", False)
    assert FLOW["allowed"]("main", "develop", True)


def test_a02_branch_collision(repo):
    repo("branch", WORK, "origin/develop")
    existing = repo("rev-parse", WORK)
    repo("commit", "--allow-empty", "-m", "fix: newer")
    with pytest.raises(subprocess.CalledProcessError):
        repo("switch", "-c", WORK, "main")
    assert repo("rev-parse", WORK) == existing


def admissible(profile, reviewers, ci="success"):
    """Model A (ordinary) and C (high risk) only here. KronPlan runs B."""
    if ci != "success":
        return False
    if profile == "A":
        return True
    eligible = set()
    for login, write in reviewers:
        review = {
            "author": {"login": login, "__typename": "User"},
            "authorCanPushToRepository": write,
            "state": "APPROVED",
            "commit": {"oid": "current"},
        }
        pr = {
            "author": {"login": "owner"},
            "headRefOid": "current",
            "latestOpinionatedReviews": {"nodes": [review], "pageInfo": {"hasNextPage": False}},
            "reviewThreads": {"nodes": [], "pageInfo": {"hasNextPage": False}},
        }
        if GATES["reviewed"](pr, "current"):
            eligible.add(login.casefold())
    if profile == "B":
        return bool(eligible)
    return profile == "C" and len(eligible) >= 2 and "lead" in eligible


@pytest.mark.parametrize(
    "profile,reviewers,expected",
    [
        ("A", [], True),
        ("B", [], False),
        ("B", [("reader", False)], False),
        ("B", [("owner", True)], False),
        ("B", [("peer", True)], True),
        ("C", [], False),
        ("C", [("lead", True), ("Lead", True)], False),
        ("C", [("peer", True), ("other", True)], False),
        ("C", [("lead", True), ("peer", True)], True),
    ],
)
def test_a02_governance(profile, reviewers, expected):
    assert admissible(profile, reviewers) is expected
    assert not admissible(profile, reviewers, ci="failure")


def test_a03_failed_check_keeps_base(repo):
    repo("switch", "-c", WORK, "develop")
    repo("commit", "--allow-empty", "-m", "fix: broken")
    base = repo("rev-parse", "develop")
    result = subprocess.run([sys.executable, "-c", "raise SystemExit(1)"], check=False)
    if admissible("B", [("peer", True)], "failure" if result.returncode else "success"):
        repo("switch", "develop")
        repo("merge", "--ff-only", WORK)
    assert repo("rev-parse", "develop") == base


@pytest.mark.parametrize("case", ["clean", "advanced", "dependent", "protected", "open"])
def test_a03_squash_hygiene(repo, case):
    repo("switch", "-c", WORK, "develop")
    Path("change").write_text("fix")
    repo("add", "change")
    repo("commit", "-m", "fix: sample")
    reviewed = repo("rev-parse", "HEAD")
    repo("switch", "develop")
    integrated = None
    if case != "open":
        repo("merge", "--squash", WORK)
        repo("commit", "-m", "fix: sample (#99)", "-m", TRAILER)
        integrated = repo("rev-parse", "HEAD")
        assert repo("log", "-1", "--format=%(trailers:key=Co-authored-by)") == TRAILER
    if case == "advanced":
        repo("switch", WORK)
        repo("commit", "--allow-empty", "-m", "fix: later")
        repo("switch", "develop")
    if case == "dependent":
        repo("branch", "fix/kp-100-child", WORK)
    protected = {"main", "develop"}
    if case == "protected":
        protected.add(WORK)
    branches = repo("branch", "--contains", WORK, "--format=%(refname:short)").splitlines()
    if (
        integrated is not None
        and repo("merge-base", integrated, "develop") == integrated
        and WORK not in protected
        and branches == [WORK]
        and not repo("diff", "--name-only", "develop", WORK)
        and repo("rev-parse", WORK) == reviewed
    ):
        # Compare-and-delete the exact synthetic ref, only inside this test repository.
        repo("update-ref", "-d", "refs/heads/" + WORK, reviewed)
    remaining = set(repo("branch", "--format=%(refname:short)").splitlines())
    assert {"main", "develop"} <= remaining
    assert (WORK in remaining) == (case != "clean")


def test_a04_hotfix_release_and_propagation(repo):
    repo("tag", "-a", "v1.0.0", "-m", "deployed")
    repo("commit", "--allow-empty", "-m", "feat: not deployed")
    repo("update-ref", "refs/remotes/origin/main", "main")
    repo("switch", "-c", "hotfix/kp-99-fix", "v1.0.0")
    Path("patch").write_text("safe")
    repo("add", "patch")
    repo("commit", "-m", "fix: patch")
    patch = repo("rev-parse", "HEAD")
    assert repo("rev-parse", "HEAD^") != repo("rev-parse", "main")
    repo("tag", "-a", "v1.0.1", "-m", "candidate")
    assert not FLOW["release_allowed"]("refs/tags/v1.0.1")
    repo("switch", "develop")
    repo("merge", "--ff-only", "main")
    repo("cherry-pick", patch)
    repo("switch", "main")
    repo("merge", "--no-ff", "develop", "-m", "promotion")
    repo("update-ref", "refs/remotes/origin/main", "main")
    repo("tag", "-a", "v1.0.2", "-m", "approved fixture")
    assert FLOW["release_allowed"]("refs/tags/v1.0.2")
    assert repo("show", "main:patch") == repo("show", "develop:patch") == "safe"


def test_a04_rollback_preserves_history(repo):
    repo("switch", "-c", "fix/kp-99-revert", "develop")
    good = repo("rev-parse", "HEAD^{tree}")
    Path("regression").write_text("bad")
    repo("add", "regression")
    repo("commit", "-m", "feat: regression")
    bad = repo("rev-parse", "HEAD")
    repo("revert", "--no-edit", bad)
    assert repo("rev-parse", "HEAD^") == bad
    assert repo("rev-parse", "HEAD^{tree}") == good


def test_a05_audit_rejects_late_evidence():
    summarize = runpy.run_path(str(ROOT / ".github/scripts/audit_pr.py"))["summarize"]
    before = "2026-12-16T13:52:00Z"
    after = "2026-12-16T13:52:49Z"
    check = {"name": "CI", "startedAt": before, "completedAt": before, "conclusion": "SUCCESS"}
    pr = {
        "mergedAt": "2026-12-16T13:52:35Z",
        "commits": [{"committedDate": before}],
        "headRefOid": "head",
        "statusCheckRollup": [check, {**check, "name": "G4", "completedAt": after}],
        "reviews": [{"state": "APPROVED", "commit": {"oid": "old"}, "submittedAt": before}],
    }
    result = summarize([pr])
    assert result["ci_before_merge"] == 1
    assert result["g4_before_merge"] == result["approval_on_head_before_merge"] == 0
    assert result["median_commit_to_merge_s"] == 35
    assert summarize([])["median_commit_to_merge_s"] is None
