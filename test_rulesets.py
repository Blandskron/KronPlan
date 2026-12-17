"""Offline contract checks for the proposed GitHub rulesets."""

import json
from pathlib import Path

import pytest


def policy(name, target, ref):
    path = Path(__file__).parent / "docs/engineering/rulesets" / f"{name}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["target"] == target
    assert data["enforcement"] == "active"
    assert data["conditions"] == {"ref_name": {"include": [ref], "exclude": []}}
    rules = {rule["type"]: rule.get("parameters") for rule in data["rules"]}
    assert len(rules) == len(data["rules"])
    return data["bypass_actors"], rules


@pytest.mark.parametrize("branch", ["main", "develop"])
def test_branch_rules(branch):
    bypass, rules = policy(branch, "branch", f"refs/heads/{branch}")
    assert not bypass
    assert set(rules) == {"deletion", "non_fast_forward", "pull_request", "required_status_checks"}
    review = rules["pull_request"]
    assert review["required_approving_review_count"] == 1
    assert review["dismiss_stale_reviews_on_push"]
    assert review["require_code_owner_review"]
    assert review["require_last_push_approval"]
    assert review["required_review_thread_resolution"]
    methods = ["merge"] if branch == "main" else ["merge", "squash"]
    assert review["allowed_merge_methods"] == methods
    checks = rules["required_status_checks"]
    assert checks["strict_required_status_checks_policy"]
    assert checks["required_status_checks"] == [
        {"context": "CI", "integration_id": 15368},
        {"context": "G4", "integration_id": 15368},
    ]


def test_tag_creation_exception_cannot_override_immutability():
    bypass, rules = policy("tags", "tag", "refs/tags/v*")
    assert not bypass
    assert set(rules) == {"update", "deletion"}
    actors, creation = policy("tag-creation", "tag", "refs/tags/v*")
    assert set(creation) == {"creation"}
    assert actors == [{"actor_type": "RepositoryRole", "actor_id": 5, "bypass_mode": "always"}]
