#!/usr/bin/env bash
set -euo pipefail

CLEAN_STAMP=/data/state/last-clean

run_once() {
  bash /workspace/scripts/local_pipeline.sh || true
}

# Prune old patched builds/originals every CLEAN_EVERY_DAYS days (0 disables). Runs
# between builds so it never races the pipeline; the last run time lives in the state volume.
maybe_clean() {
  local every=${CLEAN_EVERY_DAYS:-7} now last
  [ "$every" -gt 0 ] || return 0
  now=$(date -u +%s)
  last=$(cat "$CLEAN_STAMP" 2>/dev/null || echo 0)
  [ $((now - last)) -ge $((every * 86400)) ] || return 0
  echo "clean: keeping ${CLEAN_KEEP:-1} build(s) and ${CLEAN_ORIGINALS:-1} original(s) per app"
  if python3 /workspace/scripts/clean_patched.py \
      --keep "${CLEAN_KEEP:-1}" --originals "${CLEAN_ORIGINALS:-1}" --notify; then
    echo "$now" > "$CLEAN_STAMP"
  fi
}

if [ "${1:-daemon}" = "once" ]; then
  exec bash /workspace/scripts/local_pipeline.sh
fi

if [ "${1:-daemon}" = "clean" ]; then
  exec python3 /workspace/scripts/clean_patched.py \
    --keep "${CLEAN_KEEP:-1}" --originals "${CLEAN_ORIGINALS:-1}" --notify
fi

run_once
maybe_clean || true
while true; do
  now=$(date -u +%s)
  next=$(date -u -d 'tomorrow 21:00' +%s)
  today=$(date -u -d 'today 21:00' +%s)
  if [ "$now" -lt "$today" ]; then next=$today; fi
  sleep $((next - now))
  run_once
  maybe_clean || true
done
