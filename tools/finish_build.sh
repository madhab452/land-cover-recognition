#!/bin/bash
# Finish the 20 % build, surviving crashes and stalls.
#
# Two failure modes were observed on this link:
#   * the signed HF CDN URL expires after ~1 h and requests then hang
#     (fixed in tools/build_subset_local.py, which re-resolves every 20 min);
#   * a long range of the machine sleeping / DNS dying killed the whole pool
#     (fixed there too: failed runs are retried, not fatal).
# This wrapper adds the last line of defence: if manifest.json is missing and the
# job dies (or writes nothing for 15 min), it restarts with --resume.
set -u
cd /Users/madhab/Code/potsdam/jupiter/land-cover || exit 1

LOG=/private/var/folders/qb/243t8q6j4z9c0vv21zywv3zm0000gn/T/opencode/build20_supervisor.log
OUT=data_20pct

for attempt in $(seq 1 40); do
  [ -f "$OUT/manifest.json" ] && break
  echo "$(date +%H:%M:%S) attempt $attempt: starting (files on disk: $(find "$OUT" -name '*.npy.zst' | wc -l | tr -d ' '))" >> "$LOG"

  # -i idle -m disk -s system: keep the machine awake for the whole build
  caffeinate -ims ~/python-env/bin/python tools/build_subset_local.py \
      --resume --workers 48 >> "$LOG" 2>&1 &
  pid=$!

  while kill -0 "$pid" 2>/dev/null; do
    sleep 30
    if [ -f "$OUT/status.json" ]; then
      age=$(( $(date +%s) - $(stat -f %m "$OUT/status.json") ))
      if [ "$age" -gt 900 ]; then
        echo "$(date +%H:%M:%S) stall: no value written for ${age}s, killing attempt $attempt" >> "$LOG"
        pkill -9 -f "build_subset_local.py --resume" 2>/dev/null
        sleep 2
        break
      fi
    fi
  done
  wait "$pid" 2>/dev/null

  [ -f "$OUT/manifest.json" ] && break
  echo "$(date +%H:%M:%S) attempt $attempt ended without manifest; restarting in 20s" >> "$LOG"
  sleep 20
done

if [ -f "$OUT/manifest.json" ]; then
  echo "$(date +%H:%M:%S) BUILD COMPLETE" >> "$LOG"
else
  echo "$(date +%H:%M:%S) SUPERVISOR OUT OF ATTEMPTS" >> "$LOG"
fi
