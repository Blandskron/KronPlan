"""Summarize merged PR evidence from gh JSON without retaining names or review bodies."""

import json
import statistics
import sys
from datetime import datetime


def timestamp(value):
    return datetime.fromisoformat(value)


def summarize(prs):
    elapsed = []
    result = {
        "merged": len(prs),
        "ci_before_merge": 0,
        "g4_before_merge": 0,
        "approval_on_head_before_merge": 0,
        "missing_commit_time": 0,
    }
    for pr in prs:
        merged = timestamp(pr["mergedAt"])
        commits = pr["commits"]
        if commits and len(commits) < 100:
            first = min(timestamp(c["committedDate"]) for c in commits)
            if first <= merged:
                elapsed.append((merged - first).total_seconds())
        for name in ("CI", "G4"):
            checks = [
                check
                for check in pr["statusCheckRollup"]
                if check.get("name") == name
                and check.get("startedAt")
                and timestamp(check["startedAt"]) <= merged
            ]
            if checks:
                latest = max(checks, key=lambda c: timestamp(c["startedAt"]))
                if (
                    latest.get("conclusion") == "SUCCESS"
                    and latest.get("completedAt")
                    and timestamp(latest["completedAt"]) <= merged
                ):
                    result[f"{name.lower()}_before_merge"] += 1
        # An observed approval is not proof of human identity or write permissions.
        if any(
            r["state"] == "APPROVED"
            and (r.get("commit") or {}).get("oid") == pr["headRefOid"]
            and timestamp(r["submittedAt"]) <= merged
            for r in pr["reviews"]
        ):
            result["approval_on_head_before_merge"] += 1
    result["missing_commit_time"] = len(prs) - len(elapsed)
    result["median_commit_to_merge_s"] = statistics.median(elapsed) if elapsed else None
    return result


if __name__ == "__main__":
    print(json.dumps(summarize(json.load(sys.stdin)), indent=2))
