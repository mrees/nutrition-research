#!/bin/bash
# Publish web/ to https://awake-poplar-bwh6.here.now/ (nutrition.here.now/nutrition-research).
# Runs OUTSIDE Claude's sandbox (launchd or by hand), so it has network access and ~/.herenow/credentials.
# Idempotent: unchanged files are skipped. Only ever publishes to slug awake-poplar-bwh6.
set -u
PROJECT="$(cd "$(dirname "$0")/.." && pwd)"
SLUG="awake-poplar-bwh6"
LOG="$PROJECT/project_activity_log.md"
TODAY=$(date +%F)

cd "$PROJECT" || exit 1
python3 sources/briefing_links.py >/dev/null 2>&1
python3 summary-archive/update-archive.py >/dev/null 2>&1

# The newest briefing page on disk must be the one the live site lists.
NEWEST=$(cd web && ls briefing-20*.html | sort | tail -1)

cd web || exit 1   # publish.sh reads .herenow/state.json from the cwd
OUT=$(bash "$HOME/.claude/skills/here-now/scripts/publish.sh" . --slug "$SLUG" --client claude-code 2>&1)
RC=$?
VER=$(printf '%s\n' "$OUT" | sed -n 's/^publish_result.live_version_id=//p')
CODE=$(curl -sS -o /dev/null -w "%{http_code}" "https://$SLUG.here.now/$NEWEST" 2>&1)

if [ $RC -eq 0 ] && [ -n "$VER" ] && [ "$CODE" = "200" ]; then
  MSG="- $TODAY: publish-site.sh (outside the sandbox) published web/ to https://$SLUG.here.now/ (version $VER); $NEWEST returns 200."
else
  MSG="- $TODAY: publish-site.sh FAILED (exit $RC, $NEWEST HTTP $CODE): $(printf '%s' "$OUT" | tail -3 | tr '\n' ' ')"
fi
grep -qF -- "$MSG" "$LOG" || echo "$MSG" >> "$LOG"
echo "$MSG"
[ $RC -eq 0 ] && [ "$CODE" = "200" ]
