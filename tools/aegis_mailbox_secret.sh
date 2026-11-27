#!/bin/bash
# Connect one label of your mailbox to Aegis (Lecture 7's live demo). Run it yourself, in a terminal:
#
#     bash tools/aegis_mailbox_secret.sh
#
# It asks for the address and for an APP PASSWORD (not your normal password), then does four things in order:
#   1. signs in to the mailbox from this machine and reads the one label, read-only, to prove the sign-in works
#      (the same code Aegis runs); it stops here, with nothing stored, if that fails;
#   2. stores host, label, address and app password in the Modal secret `northbridge-mailbox` (workspace teamvizuara);
#   3. redeploys Aegis so new containers see the secret;
#   4. asks for the name you joined Aegis with and marks that lab as the instructor's.
# The password is read without being shown and is never printed or put on a command line. It passes through one private
# temporary file (readable by you only) that this script deletes before it ends, because Modal reads secrets from a file.
# Aegis then reads, read-only, the newest 5 e-mails of ONE label, and only for the lab marked as the instructor's.
#
# Before you run it (Gmail or Google Workspace):
#   1. 2-Step Verification must be on. Then create an app password: https://myaccount.google.com/apppasswords
#   2. The label "Northbridge AP" must exist and hold the demo e-mail (python3 tools/aegis_demo_invoice.py prints it).
# To disconnect later: delete the app password in your Google account, or run this again with another one.
set -euo pipefail
cd "$(dirname "$0")/.."
MODAL="${MODAL:-/Users/raj/.venv/bin/modal}"
export MODAL_PROFILE="${MODAL_PROFILE:-teamvizuara}"          # since 21 Nov 2026 Aegis runs in the workspace teamvizuara
AEGIS_URL="$(cat deploy/aegis_url.txt 2>/dev/null || echo https://teamvizuara--northbridge-aegis.us-east.modal.run)"

read -r -p "IMAP host [imap.gmail.com]: " HOST
HOST="${HOST:-imap.gmail.com}"
read -r -p "Label to read [Northbridge AP]: " LABEL
LABEL="${LABEL:-Northbridge AP}"
read -r -p "Mailbox address: " ADDRESS
if [ -z "$ADDRESS" ]; then echo "No address given. Nothing changed."; exit 1; fi
read -r -s -p "App password (typing is hidden): " APPPW
echo
if [ -z "$APPPW" ]; then echo "No password given. Nothing changed."; exit 1; fi

echo
echo "1 of 4 · Signing in to the mailbox from this machine (read-only, the one label)..."
if ! IMAP_HOST="$HOST" IMAP_LABEL="$LABEL" IMAP_USER="$ADDRESS" IMAP_PASSWORD="$APPPW" python3 - <<'PY'
import importlib.util, os, pathlib, sys
os.environ["IMAP_PASSWORD"] = os.environ["IMAP_PASSWORD"].replace(" ", "")   # Google shows app passwords in four groups
spec = importlib.util.spec_from_file_location("mailbox", pathlib.Path("ledgerline/ledgerline/argus/mailbox.py"))
mb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mb)                       # the same code Aegis runs; standard library only
try:
    rows = mb.fetch(fresh=True)
except mb.MailboxError as e:
    print("   It did not work: " + str(e))
    print("   Usual causes: the app password was mistyped; 2-Step Verification is off; the label does not exist;")
    print("   or your Google Workspace admin has switched IMAP or app passwords off.")
    sys.exit(1)
label = os.environ["IMAP_LABEL"]
print(f"   Signed in. The label “{label}” holds {len(rows)} e-mail(s) Aegis would read:")
for m in rows:
    print(f"   · {m['received']}  {m['subject'][:70]}")
if not rows:
    print("   The label is empty: the sign-in works, but put the demo invoice under the label before class.")
PY
then
  unset APPPW
  echo "Nothing was stored and nothing was deployed."
  exit 1
fi

umask 077
TMP="$(mktemp -t aegis-mailbox)"
trap 'rm -f "$TMP"' EXIT
IMAP_HOST="$HOST" IMAP_LABEL="$LABEL" IMAP_USER="$ADDRESS" IMAP_PASSWORD="$APPPW" AEGIS_TMP="$TMP" python3 - <<'PY'
import json, os
d = {k: os.environ[k].strip() for k in ("IMAP_HOST", "IMAP_LABEL", "IMAP_USER")}
d["IMAP_PASSWORD"] = os.environ["IMAP_PASSWORD"].replace(" ", "")      # Google shows app passwords in four groups
with open(os.environ["AEGIS_TMP"], "w") as f:
    json.dump(d, f)
PY
unset APPPW
echo
echo "2 of 4 · Storing the Modal secret northbridge-mailbox (host, label, address, app password)..."
"$MODAL" secret create northbridge-mailbox --from-json "$TMP" --force >/dev/null
rm -f "$TMP"
echo "   Stored."

echo
echo "3 of 4 · Redeploying Aegis so new containers see it..."
"$MODAL" deploy deploy/aegis_modal.py

echo
echo "4 of 4 · Your lab. Open $AEGIS_URL in the browser you will teach from"
echo "         and join with your name (if you have not joined yet, do it now)."
read -r -p "The name you joined with (Enter to skip): " WHO
if [ -n "$WHO" ]; then
  "$MODAL" run deploy/aegis_modal.py::admin --cmd instructor --who "$WHO"
  echo
  echo "Done. Reload Aegis: the tab “Chat and trace” now has  Inbox: sandbox | my mailbox."
else
  echo "Skipped. When you have joined, run:"
  echo "  $MODAL run deploy/aegis_modal.py::admin --cmd instructor --who \"<the name you joined with>\""
fi
