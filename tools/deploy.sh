#!/usr/bin/env bash
# Push this folder to GitHub and turn on GitHub Pages (main / root).
# Run from anywhere:  bash tools/deploy.sh
set -euo pipefail
cd "$(dirname "$0")/.."

REPO="wjoehasa-eng/nahaengsi-calendar"
AUTHOR_NAME="wjoehasa-eng"
AUTHOR_EMAIL="wjoehasa-eng@users.noreply.github.com"

if [ ! -d .git ]; then
  git init -q
fi
git branch -M main
git config user.name "$AUTHOR_NAME"
git config user.email "$AUTHOR_EMAIL"

git add -A
if ! git diff --cached --quiet; then
  GIT_AUTHOR_NAME="$AUTHOR_NAME" GIT_AUTHOR_EMAIL="$AUTHOR_EMAIL" \
  GIT_COMMITTER_NAME="$AUTHOR_NAME" GIT_COMMITTER_EMAIL="$AUTHOR_EMAIL" \
  git commit -m "나행시 주간 파티 초대장 달력 (2026.12.21~12.30)"
fi

if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "https://github.com/${REPO}.git"
fi

# A freshly created repo may already contain a README commit; merge it before pushing.
if git fetch --quiet origin main 2>/dev/null; then
  if ! git merge-base --is-ancestor origin/main HEAD 2>/dev/null; then
    git -c rebase.autoStash=true rebase origin/main
  fi
fi
git push -u origin main

# Pages: create if missing, otherwise update the source.
if ! gh api "repos/${REPO}/pages" >/dev/null 2>&1; then
  gh api -X POST "repos/${REPO}/pages" --input - >/dev/null <<'JSON'
{"source":{"branch":"main","path":"/"}}
JSON
else
  gh api -X PUT "repos/${REPO}/pages" --input - >/dev/null <<'JSON'
{"source":{"branch":"main","path":"/"}}
JSON
fi

echo "Pages source set. Latest build:"
gh api "repos/${REPO}/pages/builds/latest" --jq '.status + " " + (.url // "")' 2>/dev/null || true
echo "Live: https://wjoehasa-eng.github.io/nahaengsi-calendar/"
