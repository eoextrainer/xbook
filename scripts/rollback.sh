#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if ! git rev-parse --git-dir > /dev/null 2>&1; then
  echo "Not a git repository." >&2
  exit 1
fi

TAG=${1:-""}
if [[ -z "$TAG" ]]; then
  echo "Usage: ./scripts/rollback.sh <tag>" >&2
  echo "Available tags:" >&2
  git tag -l | tail -n 20
  exit 1
fi

git fetch --tags || true

git checkout "$TAG"

echo "Checked out tag: $TAG"
