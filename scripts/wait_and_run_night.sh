#!/usr/bin/env bash
# Wait until a GMT+8 datetime then run a night script.
# Usage: scripts/wait_and_run_night.sh "2026-08-31 21:00:00" scripts/run_night1.sh
set -euo pipefail
TARGET="$1"
SCRIPT="$2"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
export TZ=Asia/Shanghai

echo "Waiting until $TARGET Asia/Shanghai to run $SCRIPT"
while true; do
  NOW=$(date '+%Y-%m-%d %H:%M:%S')
  NOW_S=$(date -j -f '%Y-%m-%d %H:%M:%S' "$NOW" '+%s' 2>/dev/null || date -d "$NOW" '+%s')
  TARGET_S=$(date -j -f '%Y-%m-%d %H:%M:%S' "$TARGET" '+%s' 2>/dev/null || date -d "$TARGET" '+%s')
  if [[ "$NOW_S" -ge "$TARGET_S" ]]; then
    break
  fi
  SLEEP=$(( TARGET_S - NOW_S ))
  if [[ $SLEEP -gt 120 ]]; then SLEEP=120; fi
  echo "[$(date '+%H:%M:%S')] ${SLEEP}s until window..."
  sleep "$SLEEP"
done

# End window check: refuse if past 09:00 next calendar logic left to caller
echo "Starting $SCRIPT at $(date)"
bash "$SCRIPT"
