#!/usr/bin/env bash
set -euo pipefail
expected=$(git rev-parse HEAD)
cd "$1"
sha256sum kronplan.tar.gz image.id commit.sha | cmp - SHA256SUMS
test "$(cat commit.sha)" = "$expected"
docker load --input kronplan.tar.gz
test "$(docker image inspect --format '{{.Id}}' kronplan:ci)" = "$(cat image.id)"
