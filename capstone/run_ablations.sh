#!/bin/bash
# The runs that are not shown live in class. Each line is one row of an ablation table.
# Run from the capstone folder:   bash run_ablations.sh      (about 25 minutes, about US$12)
# One run at a time: two runs at once exceed the class gateway's limit of 240 model calls a minute.
set -u
PY=.venv/bin/python
run() { echo "=== $(date -u +%H:%M:%S) $*"; $PY "$@" 2>&1 | tail -6; }
run score.py step1_loop
run score.py step2_tools --set tool_descriptions=bare
run score.py step3_policy --set policy=retrieved
run score.py step3_policy --set model=claude-haiku-5-5
bash run_patterns.sh
echo "=== $(date -u +%H:%M:%S) ablations done"
