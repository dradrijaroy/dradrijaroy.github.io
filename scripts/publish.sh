#!/usr/bin/env bash
# Build and check the site. Pushes to branch main only with --publish.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

python -m pytest -q
rm -rf _site _generated
# Quarto reads includes before its pre-render hook, so build the fragments first.
python scripts/build_pages.py
quarto render
python scripts/check_privacy.py data _site ./*.qmd

work=$(mktemp -d)
trap 'git worktree remove --force "$work" 2>/dev/null || true' EXIT
git fetch -q origin
if git show-ref -q refs/remotes/origin/main; then
  git worktree add -q -B main "$work" origin/main
elif git show-ref -q refs/heads/main; then
  git worktree add -q "$work" main
else
  git worktree add -q --detach "$work"   # first publish: start an empty branch
  git -C "$work" checkout -q --orphan main
fi

find "$work" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
cp -r _site/. "$work"/
touch "$work/.nojekyll"
git -C "$work" add -A -f

if [ "${1:-}" != "--publish" ]; then
  echo "dry run: all checks passed, nothing committed or pushed"
  exit 0
fi
if ! git -C "$work" diff --cached --quiet; then
  git -C "$work" commit -qm "Publish site"
fi
git -C "$work" push -u origin main
