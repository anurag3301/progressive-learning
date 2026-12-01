#!/bin/bash
# Nightly AI writing run on the VPS: 04:00 IST via the systemd user timer
# (automation/systemd/pl-nightly.timer). Writes the next videos' sources (demos,
# script, scenes), lint-checks them without rendering, and commits each finished
# video to the branch vps/nightly. The PC fetches that branch at login and renders.
#
#   PL_VIDEOS=2 automation/nightly.sh     # override how many videos (default 3)
set -uo pipefail
# The merge below can rewrite this very file; bash reads scripts lazily, so run from a copy.
if [ -z "${PL_NIGHTLY_COPY:-}" ]; then
    cp "$0" /tmp/pl-nightly.sh && PL_NIGHTLY_COPY=1 exec bash /tmp/pl-nightly.sh "$@"
fi
# one writer at a time: a queued run (automation/pl_queue.sh) waits for the nightly and vice versa
exec 9>/tmp/pl-writer.lock
flock 9
REPO="$HOME/progressive-learning"
CLAUDE="$HOME/.local/bin/claude"
N="${PL_VIDEOS:-3}"
DATE="$(date +%F)"
LOGDIR="$REPO/temp/nightly"
export PATH="$HOME/.local/bin:$PATH" JOBS=1 PYTHONIOENCODING=utf-8

cd "$REPO" || exit 1
mkdir -p "$LOGDIR"
LOG="$LOGDIR/$DATE.log"
exec >>"$LOG" 2>&1
echo "=== nightly $DATE $(date +%T) videos=$N"

# work on the long-lived branch, with whatever the PC pushed to main merged in
git checkout -q vps/nightly 2>/dev/null || git checkout -q -b vps/nightly main
git merge -q --no-edit main || { echo "merge with main failed"; git merge --abort; exit 1; }

PROMPT="$(sed -e "s/{{N}}/$N/g" -e "s/{{DATE}}/$DATE/g" automation/nightly_prompt.md)"
"$CLAUDE" -p "$PROMPT" \
    --settings automation/nightly_settings.json \
    --permission-mode acceptEdits \
    --output-format text
rc=$?

git tag -f "vps-$DATE" >/dev/null
echo "=== done $(date +%T) claude exit $rc"
git log --oneline main..vps/nightly | head -20
