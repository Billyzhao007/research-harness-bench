#!/usr/bin/env bash
# Create private GitHub repo. Requires: gh auth login
set -euo pipefail
cd "$(dirname "$0")/.."
REPO_NAME="${1:-ResearchHarness-Bench}"

if ! gh auth status >/dev/null 2>&1; then
  echo "Run: gh auth login"
  exit 1
fi

git init -b main 2>/dev/null || git branch -M main
gh repo create "$REPO_NAME" --private --source=. --remote=origin --description "Research-oriented agent harness benchmark"
echo "Private repo created. Push with: git push -u origin main"
echo "WARNING: ensure .env is NOT staged before push."
