#!/usr/bin/env bash
# Publish a locked chart to https://mushin.space/charts/<codename>/ (GitHub Pages, repo metaseonso/mushin.space, branch main).
#   publish.sh charts/<slug>/index.html <codename> [path-to-mushin.space-clone]
# The file must be the output of lock.py: it refuses anything that is not a sealed page.
set -euo pipefail
FILE="$1"; CODE="$2"; REPO="${3:-${MUSHIN_DIR:-$HOME/mushin.space}}"
[[ "$CODE" =~ ^[a-z0-9][a-z0-9-]{1,40}$ ]] || { echo "codename: lowercase letters, digits, hyphens"; exit 1; }
grep -q "const SEALED = " "$FILE" || { echo "$FILE is not a locked page. Run lock.py first."; exit 1; }
[ -d "$REPO/.git" ] || { echo "No mushin.space clone at $REPO (add_repo metaseonso/mushin.space with push access, then clone it there)."; exit 1; }
git -C "$REPO" pull -q --ff-only origin main || true
mkdir -p "$REPO/charts/$CODE"
cp "$FILE" "$REPO/charts/$CODE/index.html"
[ -f "$REPO/charts/index.html" ] || printf '<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex, nofollow"><title>Charts</title><meta http-equiv="refresh" content="0; url=/">\n' > "$REPO/charts/index.html"
git -C "$REPO" add "charts/$CODE/index.html" charts/index.html
if git -C "$REPO" diff --cached --quiet; then echo "No change to publish."; else
  git -C "$REPO" commit -q -m "Publish chart ${CODE}${COMMIT_TRAILER:+

$COMMIT_TRAILER}"
  for i in 1 2 3 4; do git -C "$REPO" -c push.negotiate=true push -q origin HEAD:main && break || sleep $((2 ** i)); done
fi
URL="https://mushin.space/charts/$CODE/"
echo "Waiting for GitHub Pages: $URL"
for i in $(seq 1 40); do
  if curl -fsS "$URL" 2>/dev/null | grep -q "const SEALED = "; then echo "LIVE: $URL"; exit 0; fi; sleep 10
done
echo "Pushed, but the page was not live after about 6 minutes. Check the repo's Pages build."; exit 2
