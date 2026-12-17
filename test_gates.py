import runpy
from pathlib import Path

import pytest

gates = runpy.run_path(str(Path(__file__).parent / ".github/scripts/gates.py"))


@pytest.mark.parametrize("invalid", ["title", "ticket", "author", "email", "subject", "empty"])
def test_identity(invalid):
    pr = {"head": {"ref": "ci/kp-14-gates"}, "title": "ci: controles KP-14", "user": {"login": "a"}}
    commits = [["Ana", "a@example.org", "ci: controles"]]
    check = gates["identity"]
    check(pr, commits)
    if invalid == "title":
        pr["title"] = "KP-14"
    elif invalid == "ticket":
        pr["title"] = "ci: KP-140"
    elif invalid == "author":
        pr["user"]["login"] = ""
    elif invalid == "empty":
        commits.clear()
    else:
        commits[0][1 if invalid == "email" else 2] = "invalid"
    with pytest.raises(ValueError):
        check(pr, commits)


@pytest.mark.parametrize(
    "invalid",
    ["stale", "bot", "self", "read", "threads", "missing", "changes", "truncated", "new-head"],
)
def test_review(invalid):
    review = {
        "state": "APPROVED",
        "authorCanPushToRepository": True,
        "author": {"login": "ana", "__typename": "User"},
        "commit": {"oid": "abc"},
    }
    reviews = {"nodes": [review], "pageInfo": {"hasNextPage": False}}
    threads = {"nodes": [], "pageInfo": {"hasNextPage": False}}
    pr = {
        "headRefOid": "abc",
        "author": {"login": "bob"},
        "latestOpinionatedReviews": reviews,
        "reviewThreads": threads,
    }
    check = gates["reviewed"]
    assert check(pr, "abc")
    if invalid == "stale":
        review["commit"]["oid"] = "old"
    elif invalid == "bot":
        review["author"]["__typename"] = "Bot"
    elif invalid == "self":
        review["author"]["login"] = "Bob"
    elif invalid == "read":
        review["authorCanPushToRepository"] = False
    elif invalid == "threads":
        threads["nodes"].append({"isResolved": False})
    elif invalid == "missing":
        reviews["nodes"].clear()
    elif invalid == "changes":
        reviews["nodes"].append({"state": "CHANGES_REQUESTED"})
    elif invalid == "truncated":
        reviews["pageInfo"]["hasNextPage"] = True
    else:
        pr["headRefOid"] = "def"
    assert not check(pr, "abc")
