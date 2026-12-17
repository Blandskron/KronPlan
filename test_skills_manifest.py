"""Validate the local Git skills catalog without requiring a Codex installation."""

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "docs/engineering/skills-manifest.json"
VERSION = "1.1.0"
PREFIX = "blandskron-git-"


def catalog():
    instructions = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    routes = re.findall(
        r"^\| ([^|]+) \| \[(blandskron-git-[a-z-]+)\]\(([^)]+)\) \|$",
        instructions,
        re.MULTILINE,
    )
    names = {name for _, name, _ in routes}
    folders = (ROOT / ".agents/skills").glob(f"{PREFIX}*")
    if len(routes) != 12 or len(names) != 12 or names != {p.name for p in folders}:
        raise ValueError("Expected 12 unique routes matching the Git skills on disk")

    skills = []
    for event, name, path in routes:
        if path != f".agents/skills/{name}/SKILL.md":
            raise ValueError(f"Unexpected route for {name}: {path}")
        source = ROOT / path
        text = source.read_text(encoding="utf-8")
        header, separator, body = text.removeprefix("---\n").partition("\n---\n")
        if (
            not text.startswith("---\n")
            or not separator
            or f"name: {name}" not in header.splitlines()
        ):
            raise ValueError(f"Invalid skill identity in {source}")
        if not re.search(r"^description: \S", header, re.MULTILINE):
            raise ValueError(f"Missing description in {source}")
        for link in re.findall(r"\]\(([^)]+)\)", body):
            target = (source.parent / link.split("#")[0]).resolve()
            if not target.is_relative_to(ROOT) or not target.is_file():
                raise ValueError(f"Invalid local reference in {source}: {link}")
        skills.append(
            {
                "name": name,
                "event": event,
                "path": path,
                "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            }
        )
    return {
        "standard": "BLK-ENG-001 v1.0",
        "annex": "A.1",
        "profile": "B",
        "exception": "ADR-010",
        "version": VERSION,
        "adapters": {"codex": ".agents/skills", "fallback": "AGENTS.md"},
        "encoding": "UTF-8 LF",
        "skills": skills,
    }


def test_git_skills_manifest():
    assert json.loads(MANIFEST.read_text(encoding="utf-8")) == catalog()


if __name__ == "__main__":
    if sys.argv[1:] != ["--write"]:
        raise SystemExit("Usage: python test_skills_manifest.py --write")
    contents = json.dumps(catalog(), indent=2, ensure_ascii=False)
    MANIFEST.write_text(contents + "\n", encoding="utf-8", newline="\n")
