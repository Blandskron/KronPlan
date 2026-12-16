"""Checks for pull request metadata and independent review evidence."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

SUBJECT = re.compile(
    r"(feat|fix|docs|refactor|test|chore|build|ci|perf|style|revert|security)"
    r"(\([^)\n]+\))?!?: \S.*"
)


def identity(pr, commits):
    branch = pr["head"]["ref"]
    if not pr["user"]["login"] or not SUBJECT.fullmatch(pr["title"]):
        raise ValueError("G1: missing author or invalid conventional PR title")
    if branch in ("main", "develop"):
        return  # Promotion and sync contain previously reviewed history.
    task = branch.split("/", 1)[1]
    ticket = re.match(r"(?:[a-z]+-)?[0-9]+", task).group()
    if not re.search(rf"(?<![\w-]){ticket}(?![\w-])", pr["title"], re.I):
        raise ValueError("G1: include the branch task ID in the PR title")
    if not commits:
        raise ValueError("G1: no work commits")
    for name, email, subject in commits:
        if not name.strip() or not re.fullmatch(r"[^@\s]+@[^@\s]+", email):
            raise ValueError("G1: missing commit identity")
        if not SUBJECT.fullmatch(subject):
            raise ValueError("G1: invalid conventional commit")


def reviewed(pr, expected):
    reviews = pr["latestOpinionatedReviews"]
    threads = pr["reviewThreads"]
    if pr["headRefOid"] != expected or any(
        group["pageInfo"]["hasNextPage"] for group in (reviews, threads)
    ):
        return False
    if any(not thread["isResolved"] for thread in threads["nodes"]):
        return False
    approved = False
    for review in reviews["nodes"]:
        if review["state"] == "CHANGES_REQUESTED":
            return False
        author = review["author"]
        if (
            review["state"] == "APPROVED"
            and review["authorCanPushToRepository"]
            and author
            and author["__typename"] == "User"
            and author["login"].lower() != pr["author"]["login"].lower()
            and review["commit"]
            and review["commit"]["oid"] == expected
        ):
            approved = True
    return approved


QUERY = """
query($owner:String!, $repo:String!, $number:Int!) {
 repository(owner:$owner,name:$repo) {
  pullRequest(number:$number) {
   headRefOid author {login}
   latestOpinionatedReviews(first:100) {
    nodes {state authorCanPushToRepository author {login __typename} commit {oid}}
    pageInfo {hasNextPage}
   }
   reviewThreads(first:100) { nodes {isResolved} pageInfo {hasNextPage} }
  }
 }
}
"""


if __name__ == "__main__":
    pr = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))[
        "pull_request"
    ]
    head = pr["head"]["sha"]
    if sys.argv[1:] == ["review"]:
        owner, repo = os.environ["GITHUB_REPOSITORY"].split("/")
        data = subprocess.check_output(
            [
                "gh",
                "api",
                "graphql",
                "-f",
                f"query={QUERY}",
                "-f",
                f"owner={owner}",
                "-f",
                f"repo={repo}",
                "-F",
                f"number={pr['number']}",
            ]
        )
        if not reviewed(json.loads(data)["data"]["repository"]["pullRequest"], head):
            raise SystemExit("G4: missing current independent review or unresolved discussion")
    elif sys.argv[1:] == ["identity"]:
        span = f"{pr['base']['sha']}..{head}"
        log = subprocess.check_output(
            ["git", "log", "--no-merges", "--format=%an%x00%ae%x00%s", span], encoding="utf-8"
        )
        identity(pr, [line.split("\0") for line in log.splitlines()])
    else:
        raise SystemExit("Expected identity or review")
