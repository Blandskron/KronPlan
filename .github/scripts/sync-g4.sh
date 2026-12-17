#!/usr/bin/env bash
# G4 corre en dos eventos (PR y revisión) y GitHub guarda cada ejecución como un
# check aparte con el mismo nombre: basta uno en rojo o cancelado para bloquear.
# Cada ejecución relanza las demás del mismo commit cuyo resultado difiere del
# suyo. Como todas consultan el estado vivo de la PR, convergen. El tope de
# intentos corta cualquier vaivén.
set -euo pipefail

: "${GITHUB_REPOSITORY:?}" "${HEAD_SHA:?}" "${RUN_ID:?}" "${OUTCOME:?}"
[[ "$HEAD_SHA" =~ ^[0-9a-f]{40}$ ]] || { echo "::error::SHA inválido"; exit 1; }
[[ "$RUN_ID" =~ ^[0-9]+$ ]] || { echo "::error::Run inválido"; exit 1; }

[[ "${PR_NUMBER:?}" =~ ^[1-9][0-9]*$ ]] || { echo "::error::PR inválida"; exit 1; }
passed=false
[[ "$OUTCOME" == "success" ]] && passed=true

runs=$(gh api --paginate "repos/$GITHUB_REPOSITORY/actions/workflows/review.yml/runs?head_sha=$HEAD_SHA&status=completed&per_page=100" \
  --jq ".workflow_runs[]
        | select(.id != $RUN_ID and .run_attempt < 3)
        | select(any(.pull_requests[]?; .number == $PR_NUMBER))
        | select(.conclusion == \"success\" or .conclusion == \"failure\" or .conclusion == \"cancelled\")
        | select((.conclusion == \"success\") != $passed)
        | .id")

for id in $runs; do
  if gh api -X POST "repos/$GITHUB_REPOSITORY/actions/runs/$id/rerun" >/dev/null; then
    echo "Relanzada la ejecución $id de G4"
  else
    echo "::warning::No se pudo relanzar la ejecución $id de G4"
  fi
done
