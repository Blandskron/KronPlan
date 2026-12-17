#!/usr/bin/env bash
set -euo pipefail

# flow.py cleanup ya validó la ruta. Se repite el veto a permanentes por si se llama sola.
[[ "$HEAD_REF" != main && "$HEAD_REF" != develop ]]
[[ "$HEAD_SHA" =~ ^[0-9a-f]{40}$ ]]

current=$(gh api "repos/$GITHUB_REPOSITORY/git/ref/heads/$HEAD_REF" --jq .object.sha 2>/dev/null || true)
if [[ -z "$current" ]]; then
    echo "La rama $HEAD_REF ya no existe."
    exit 0
fi
if [[ "$current" != "$HEAD_SHA" ]]; then
    echo "::warning::$HEAD_REF avanzó tras la integración ($current). Se conserva."
    exit 0
fi
dependents=$(gh pr list --repo "$GITHUB_REPOSITORY" --base "$HEAD_REF" --state open --json number --jq length)
if [[ "$dependents" != 0 ]]; then
    echo "::warning::$dependents PR abiertas apuntan a $HEAD_REF. Se conserva."
    exit 0
fi
gh api -X DELETE "repos/$GITHUB_REPOSITORY/git/refs/heads/$HEAD_REF"
echo "Rama $HEAD_REF borrada en $HEAD_SHA."
