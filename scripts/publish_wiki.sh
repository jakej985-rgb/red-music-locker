#!/usr/bin/env bash
# Copy wiki/*.md into the GitHub wiki repository of this project.
#
# Use it like this:
#   export GH_TOKEN=...        # a token with "repo" scope
#   ./scripts/publish_wiki.sh
#
# The token stays in the environment. It is sent as a request header and is
# never written to disk or to a remote URL.

set -euo pipefail

GH_OWNER="${GH_OWNER:-jakej985-rgb}"
GH_REPO="${GH_REPO:-red-music-locker}"
WIKI_DIR="${WIKI_DIR:-wiki}"

if [ -z "${GH_TOKEN:-}" ]; then
  echo "GH_TOKEN is not set. Run: export GH_TOKEN=..." >&2
  exit 1
fi

if [ ! -d "$WIKI_DIR" ]; then
  echo "No $WIKI_DIR folder in $(pwd)." >&2
  exit 1
fi

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

AUTH_HEADER="AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GH_TOKEN" | base64 | tr -d '\n')"
AUTH_GIT=(git -c "http.https://github.com/.extraheader=$AUTH_HEADER")

WIKI_URL="https://github.com/${GH_OWNER}/${GH_REPO}.wiki.git"

echo "Cloning ${GH_OWNER}/${GH_REPO}.wiki.git"
if ! "${AUTH_GIT[@]}" clone --quiet "$WIKI_URL" "$TMP_DIR/wiki"; then
  echo "Clone failed. Check two things:" >&2
  echo "1. GH_TOKEN is valid and has the repo scope." >&2
  echo "2. The Wiki tab has at least one page. GitHub makes the wiki" >&2
  echo "   repository only after the first page exists." >&2
  exit 1
fi

cp "$WIKI_DIR"/*.md "$TMP_DIR/wiki/"
cd "$TMP_DIR/wiki"

git add -A
if git diff --cached --quiet; then
  echo "The wiki is already up to date."
  exit 0
fi

git -c user.name="red-music-locker bot" -c user.email="bot@users.noreply.github.com" \
  commit --quiet -m "docs: publish wiki pages from the repo"

echo "Pushing pages"
"${AUTH_GIT[@]}" push --quiet origin HEAD
echo "Done. Pages are live at https://github.com/${GH_OWNER}/${GH_REPO}/wiki"
