#!/usr/bin/env bash
# Publish ConvexAF artifacts from the agent box into github.com/girnarholdings/GrokBotAgents (main),
# without cloning: builds a staging copy, then commits it through the GitHub Git Data API (gh api).
#   Usage: GH_TOKEN=<token with repo scope> scripts/publish.sh [YYYY-MM-DD] [AWAYHOME]
#   e.g.   scripts/publish.sh 2026-11-30 CARTB
# With no date it syncs memory/catalog/skills/tools only. Requires: gh (authenticated), python3, base64.
set -euo pipefail
REPO="${REPO:-girnarholdings/GrokBotAgents}"; BRANCH="${BRANCH:-main}"; PREFIX="ConvexAF"
DATE="${1:-}"; GAME="${2:-}"
BOX_DASH=/workspace/dashboards; NFL=/workspace/nfl-models; CAT=/workspace/model-catalog; SKILLS=/home/box/agent-data/workflows
HERE="$(cd "$(dirname "$0")/.." && pwd)"   # local ConvexAF folder holding memory/ routines/ README (if present)
T="$(mktemp -d)"; ST="$T/$PREFIX"; mkdir -p "$ST"/{dashboards,catalog,skills,tools/nfl-models,tools/model-catalog,runs,scripts}

# 1. copy (code + small data only; no caches, no __pycache__, no files > 5 MB)
cp "$CAT"/{INDEX.md,catalog.json,catalog.csv,github_repos.csv,CHANGELOG.md} "$ST/catalog/"; cp "$CAT/CATALOG.md" "$ST/catalog/MODELS.md"
for s in "$SKILLS"/*/; do mkdir -p "$ST/skills/$(basename "$s")"; cp "$s"SKILL.md "$ST/skills/$(basename "$s")/"; done
cp -r "$NFL"/{nfl_models,scripts,WORKFLOW.md,README.md} "$ST/tools/nfl-models/"; cp -r "$CAT"/{catalog_cli.py,src} "$ST/tools/model-catalog/"
cp "$HERE"/scripts/{publish.sh,build_index.py} "$ST/scripts/"
[ -d "$HERE/memory" ] && cp -r "$HERE/memory" "$ST/"; [ -d "$HERE/routines" ] && cp -r "$HERE/routines" "$ST/"; [ -f "$HERE/README.md" ] && cp "$HERE/README.md" "$ST/"
# monorepo root files (README.md, index.html, .nojekyll) if the staging root has them
for r in README.md index.html .nojekyll; do [ -f "$HERE/../$r" ] && cp "$HERE/../$r" "$T/"; done
if [ -n "$DATE" ]; then
  R="$NFL/runs/$DATE"; mkdir -p "$ST/runs/$DATE"
  find "$R" -maxdepth 1 -type f \( -name '*.md' -o -name '*.json' \) -size -5M ! -name run.json -exec cp {} "$ST/runs/$DATE/" \;
  for ext in html pdf; do f="$BOX_DASH/nfl-$DATE-$GAME.$ext"; [ -f "$f" ] && cp "$f" "$ST/dashboards/$DATE-$GAME.$ext"; done
fi
find "$T" \( -name __pycache__ -o -name '*.bak' -o -name '.*.bak' \) -prune -exec rm -rf {} +

# 2. secret scan: abort if anything token-like shows up
if grep -rEIl '(ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|gho_[A-Za-z0-9]{30,}|xox[bpa]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY)' "$T"; then
  echo "secret-like string found; aborting" >&2; exit 1; fi

# 3. merge existing dashboards already in the repo into the index, then rebuild index.html
{ gh api "repos/$REPO/contents/$PREFIX/dashboards?ref=$BRANCH" --jq '.[].name' 2>/dev/null || true; } | while read -r n; do
  [ -f "$ST/dashboards/$n" ] || [[ "$n" != *.html ]] || gh api "repos/$REPO/contents/$PREFIX/dashboards/$n?ref=$BRANCH" -H 'Accept: application/vnd.github.raw' > "$ST/dashboards/$n" || true; done
python3 "$ST/scripts/build_index.py" "$ST"

# 4. one commit via Git Data API: blobs (base64, so PDFs survive) -> tree -> commit -> move ref
BASE=$(gh api "repos/$REPO/git/ref/heads/$BRANCH" --jq .object.sha)
BASE_TREE=$(gh api "repos/$REPO/git/commits/$BASE" --jq .tree.sha)
ENTRIES="$(mktemp)"; echo '[' > "$ENTRIES"; first=1
while IFS= read -r -d '' f; do
  rel="${f#$T/}"
  sha=$(base64 -w0 "$f" | python3 -c 'import json,sys;print(json.dumps({"content":sys.stdin.read(),"encoding":"base64"}))' \
        | gh api "repos/$REPO/git/blobs" --input - --jq .sha)
  [ $first -eq 1 ] || echo ',' >> "$ENTRIES"; first=0
  printf '{"path":%s,"mode":"100644","type":"blob","sha":"%s"}' "$(python3 -c 'import json,sys;print(json.dumps(sys.argv[1]))' "$rel")" "$sha" >> "$ENTRIES"
done < <(find "$T" -type f -print0)
echo ']' >> "$ENTRIES"
TREE=$(python3 -c 'import json,sys;print(json.dumps({"base_tree":sys.argv[1],"tree":json.load(open(sys.argv[2]))}))' "$BASE_TREE" "$ENTRIES" \
       | gh api "repos/$REPO/git/trees" --input - --jq .sha)
MSG="ConvexAF publish ${DATE:-sync} ${GAME} ($(date '+%Y-%m-%d %H:%M %Z'))"
COMMIT=$(gh api "repos/$REPO/git/commits" -f message="$MSG" -f tree="$TREE" -f "parents[]=$BASE" --jq .sha)
gh api -X PATCH "repos/$REPO/git/refs/heads/$BRANCH" -f sha="$COMMIT" >/dev/null
# Pages serves from the gh-pages branch (auto-enabled when the branch was created); keep it pointed at main.
gh api -X PATCH "repos/$REPO/git/refs/heads/gh-pages" -f sha="$COMMIT" -F force=true >/dev/null 2>&1 \
  || gh api "repos/$REPO/git/refs" -f ref=refs/heads/gh-pages -f sha="$COMMIT" >/dev/null
echo "pushed $COMMIT (main + gh-pages)"
[ -n "$DATE" ] && echo "dashboard: https://girnarholdings.github.io/GrokBotAgents/$PREFIX/dashboards/$DATE-$GAME.html"
echo "landing:   https://girnarholdings.github.io/GrokBotAgents/$PREFIX/"
