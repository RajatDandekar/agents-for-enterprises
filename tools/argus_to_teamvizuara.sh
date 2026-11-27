#!/bin/bash
# Emergency move of Argus (Lecture 6's live app) to the Modal workspace `teamvizuara`, for when `rajatworkspace` is
# disabled (spend limit). Run it yourself, in a terminal:
#
#     bash tools/argus_to_teamvizuara.sh
#
# It asks for the Claude API key (typing is hidden; it is never printed or put on a command line), stores it as the
# Modal secret `forge-anthropic` in teamvizuara, creates a fresh admin token there (`rasoi-experience`), deploys Argus,
# and writes the app's new address to deploy/argus_url.txt so the admin commands find it. Nothing in rajatworkspace changes.
# Afterwards every Argus command needs  MODAL_PROFILE=teamvizuara  in front. To undo: delete deploy/argus_url.txt and run
# `MODAL_PROFILE=teamvizuara modal app stop northbridge-argus`.
set -euo pipefail
cd "$(dirname "$0")/.."
MODAL="${MODAL:-/Users/raj/.venv/bin/modal}"
export MODAL_PROFILE=teamvizuara
GUESS="https://teamvizuara--northbridge-argus.us-east.modal.run"

read -r -s -p "Claude API key (typing is hidden): " KEY
echo
if [ -z "$KEY" ]; then echo "No key given. Nothing changed."; exit 1; fi

umask 077
TMP="$(mktemp -t argus-move)"
LOG="$(mktemp -t argus-move-log)"
trap 'rm -f "$TMP" "$LOG"' EXIT
ANTHROPIC_API_KEY="$KEY" OUT="$TMP" python3 -c 'import json, os; json.dump({"ANTHROPIC_API_KEY": os.environ["ANTHROPIC_API_KEY"].strip()}, open(os.environ["OUT"], "w"))'
unset KEY
echo "1 of 3 · Storing the secrets in teamvizuara..."
"$MODAL" secret create forge-anthropic --from-json "$TMP" --force >/dev/null
OUT="$TMP" python3 -c 'import json, os, secrets; json.dump({"NORTHBRIDGE_ADMIN_TOKEN": secrets.token_urlsafe(32)}, open(os.environ["OUT"], "w"))'
"$MODAL" secret create rasoi-experience --from-json "$TMP" --force >/dev/null
rm -f "$TMP"
echo "   Stored: forge-anthropic (the Claude key), rasoi-experience (a new admin token)."

echo "2 of 3 · Deploying Argus to teamvizuara (a first build of the images: allow 5 to 15 minutes)..."
rm -f deploy/argus_url.txt
ARGUS_PUBLIC_URL="$GUESS" "$MODAL" deploy deploy/argus_modal.py 2>&1 | tee "$LOG"
REAL="$(grep -o 'https://[A-Za-z0-9-]*--northbridge-argus[A-Za-z0-9.-]*modal\.run' "$LOG" | head -1 || true)"
if [ -z "$REAL" ]; then echo "The deploy did not print the app's address. Stop here and tell Claude."; exit 1; fi
if [ "$REAL" != "$GUESS" ]; then
  echo "   The address is $REAL: deploying once more so the app knows its own address..."
  ARGUS_PUBLIC_URL="$REAL" "$MODAL" deploy deploy/argus_modal.py >/dev/null 2>&1
fi
printf '%s\n' "$REAL" > deploy/argus_url.txt

echo "3 of 3 · Checking it answers..."
curl -s -m 120 -o /dev/null -w "   %{http_code} $REAL\n" "$REAL/" || true
echo
echo "Argus is at: $REAL"
echo "Tell Claude it is done: the status check, the warm-up and the link on the slides come next."
