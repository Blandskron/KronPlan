"""Policy for pull requests and annotated releases. Run from the checkout root."""

import os
import re
import subprocess
import sys


def allowed(base, head, internal):
    if base == "main":
        return internal and head == "develop"
    if base != "develop":
        return False
    if head == "main":
        return internal
    return bool(
        re.fullmatch(
            r"(feature|fix|hotfix|docs|refactor|test|chore|ci|perf|security|spike)/"
            r"(?:[a-z]+-)?[0-9]+-[a-z0-9]+(?:-[a-z0-9]+)*",
            head,
        )
    )


def cleanup_allowed(base, head, internal):
    # Only temporary branches merged into develop. main and develop are permanent.
    return (
        internal
        and base == "develop"
        and head not in ("main", "develop")
        and allowed(base, head, internal)
    )


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def release_allowed(ref):
    # A merged feature commit is reachable from main but was never its tip.
    return (
        ref.startswith("refs/tags/")
        and git("cat-file", "-t", ref) == "tag"
        and git("rev-parse", ref + "^{commit}") == git("rev-parse", "HEAD")
        and git("rev-parse", "HEAD")
        in git("rev-list", "--first-parent", "refs/remotes/origin/main").splitlines()
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["pr"]:
        valid = allowed(
            os.environ["GITHUB_BASE_REF"],
            os.environ["GITHUB_HEAD_REF"],
            os.environ["HEAD_REPO"] == os.environ["GITHUB_REPOSITORY"],
        )
    elif sys.argv[1:] == ["cleanup"]:
        valid = cleanup_allowed(
            os.environ["BASE_REF"],
            os.environ["HEAD_REF"],
            os.environ["HEAD_REPO"] == os.environ["GITHUB_REPOSITORY"],
        )
    elif sys.argv[1:] == ["release"]:
        valid = release_allowed(os.environ["GITHUB_REF"])
    else:
        raise SystemExit("Expected pr, cleanup or release")
    if not valid:
        raise SystemExit("Invalid integration route or release tag. See CONTRIBUTING.md")
