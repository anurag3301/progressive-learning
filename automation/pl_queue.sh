#!/bin/bash
# Queue extra AI writing runs on the VPS (same job as the 04:00 nightly, any time).
# Runs are one-shot systemd user timers; they wait for each other (lock in nightly.sh).
#
#   pl_queue.sh add "2026-12-02 14:00" 3    # at that time (IST), write 3 videos
#   pl_queue.sh add "tomorrow 09:30" 2      # anything `systemd-analyze calendar` or date -d accepts
#   pl_queue.sh list                        # queued runs, plus the 04:00 nightly
#   pl_queue.sh cancel pl-q-20261202-1400   # remove one queued run
#   pl_queue.sh log                         # tail of the latest writer log
set -euo pipefail
REPO="$HOME/progressive-learning"
cmd="${1:-list}"
case "$cmd" in
add)
    when="${2:?usage: pl_queue.sh add \"<time>\" [videos]}"; n="${3:-3}"
    [[ "$n" =~ ^[1-9]$ ]] || { echo "videos must be 1-9"; exit 1; }
    ts="$(date -d "$when" '+%Y-%m-%d %H:%M:%S')" || { echo "cannot parse time: $when"; exit 1; }
    [ "$(date -d "$ts" +%s)" -gt "$(date +%s)" ] || { echo "time is in the past: $ts"; exit 1; }
    unit="pl-q-$(date -d "$ts" +%Y%m%d-%H%M)"
    systemd-run --user --unit="$unit" --on-calendar="$ts" --timer-property=AccuracySec=1s \
        --setenv=PL_VIDEOS="$n" --property=Nice=10 --property=TimeoutStartSec=5h \
        --working-directory="$REPO" /bin/bash "$REPO/automation/nightly.sh"
    echo "queued $unit: $n video(s) at $ts IST"
    ;;
list)
    systemctl --user list-timers --all --no-pager | awk 'NR==1 || /pl-q-|pl-nightly/'
    ;;
cancel)
    unit="${2:?usage: pl_queue.sh cancel <unit>}"; unit="${unit%.timer}"
    [[ "$unit" == pl-q-* ]] || { echo "only pl-q-* units can be cancelled here"; exit 1; }
    systemctl --user stop "$unit.timer" && echo "cancelled $unit"
    ;;
log)
    tail -n "${2:-40}" "$(ls -t "$REPO"/temp/nightly/*.log | head -1)"
    ;;
*) sed -n 2,10p "$0"; exit 1 ;;
esac
