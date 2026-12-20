#!/usr/bin/env bash
# Build nazm.dev from the *committed* docs/user/ at a git ref (default HEAD) and deploy it.
# Reads the repo only through `git archive`: never touches its working tree or index.
#   ./deploy.sh            build HEAD and deploy
#   ./deploy.sh <ref>      build another commit/tag
#   NO_DEPLOY=1 ./deploy.sh  build only (output in build/book)
set -euo pipefail

# Machine-specific settings live in deploy.env (git-ignored): REPO, HOST, WEBROOT.
[[ -f "$(dirname "$0")/deploy.env" ]] && source "$(dirname "$0")/deploy.env"
REPO="${REPO:-../nazm}"
HOST="${HOST:-}"
WEBROOT="${WEBROOT:-/var/www/nazm.dev}"
REF="${1:-HEAD}"
cd "$(dirname "$0")"

SHA=$(git -C "$REPO" rev-parse --short "$REF^{commit}")
rm -rf build && mkdir -p build/snapshot
git -C "$REPO" archive "$REF" docs/user README.md | tar -x -C build/snapshot
# docs/user/ is built whole (its SUMMARY.md and book.toml included); links to anything outside it
# go to GitHub at the commit.
python3 prep.py build/snapshot build/src "$(git -C "$REPO" rev-parse "$REF^{commit}")"
cp build/snapshot/docs/user/book.toml build/book.toml
printf '\n---\n\n*Built from commit `%s`.*\n' "$SHA" >> build/src/README.md

bin/mdbook build build
echo "built $SHA -> build/book"

if [[ -z "${NO_DEPLOY:-}" ]]; then
  [[ -n "$HOST" ]] || { echo "set HOST (the ssh host) in deploy.env" >&2; exit 2; }
  # win2-setup.ps1 (Windows test-PC onboarding, `irm https://nazm.dev/win2-setup.ps1 | iex`) is uploaded
  # by hand and is not part of the book: protect it from --delete (the 0.12.0 redeploy removed it).
  rsync -az --delete --filter='P /win2-setup.ps1' build/book/ "$HOST:$WEBROOT/"
  echo "deployed $SHA -> https://nazm.dev"
fi
