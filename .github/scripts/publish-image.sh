#!/usr/bin/env bash
set -euo pipefail

[[ "$GITHUB_REPOSITORY" == Blandskron/KronPlan ]]
[[ "$GITHUB_EVENT_NAME" == push && "$GITHUB_REF" == refs/heads/main ]]
[[ "$GITHUB_SHA" =~ ^[0-9a-f]{40}$ ]]
[[ "$(cat delivery/commit.sha)" == "$GITHUB_SHA" ]]
image=blandskron/kronplan
source_id=$(cat delivery/image.id)
tag="$image:sha-${GITHUB_SHA:0:12}"

# El ID procede de la verificación G5 y evita depender de una etiqueta local mutable.
docker tag "$source_id" "$tag"
docker push "$tag"
echo "Publicado $tag desde $GITHUB_SHA." >> "$GITHUB_STEP_SUMMARY"

head=$(gh api "repos/$GITHUB_REPOSITORY/git/ref/heads/main" --jq '.object.sha')
[[ "$head" =~ ^[0-9a-f]{40}$ ]]
if [[ "$head" != "$GITHUB_SHA" ]]; then
    echo "main avanzó. Se conserva latest." >> "$GITHUB_STEP_SUMMARY"
    exit 0
fi
docker tag "$source_id" "$image:latest"
docker push "$image:latest"
echo "Actualizada $image:latest." >> "$GITHUB_STEP_SUMMARY"
