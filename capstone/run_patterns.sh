#!/bin/bash
# Step 5: a workflow, an agent and a router on the same requests.   bash run_patterns.sh   (about 8 minutes, about US$4)
set -u
PY=.venv/bin/python
run() { echo "=== $(date -u +%H:%M:%S) $*"; $PY "$@" 2>&1 | tail -6; }
run score.py workflow --tasks plain
run score.py step4_memory --tasks plain
run score.py step5_router --tasks plain
run score.py workflow --tasks cancel
run score.py step4_memory --tasks cancel
run score.py step5_router --tasks cancel --set stuck_on_repeat=false   # the first version of the router
run score.py step5_router --tasks cancel
echo "=== $(date -u +%H:%M:%S) patterns done"
