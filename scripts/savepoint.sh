#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if ! git rev-parse --git-dir > /dev/null 2>&1; then
  echo "Not a git repository." >&2
  exit 1
fi

LABEL=${1:-"savepoint"}
STAMP=$(date +"%Y%m%d-%H%M%S")
TAG="${LABEL}-${STAMP}"

git add -A

git commit -m "savepoint: ${LABEL} ${STAMP}" || true

git tag -a "$TAG" -m "Savepoint ${LABEL} at ${STAMP}"

echo "Created savepoint tag: $TAG"
