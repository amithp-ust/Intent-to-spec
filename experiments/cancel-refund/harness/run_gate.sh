#!/usr/bin/env bash
# usage: run_gate.sh <context-dir> <log-file> <feature-folder-name>   (patient about network outages)
. "$(cygpath -u "$USERPROFILE")/AppData/Local/Temp/claude/ab4a09be1d42eeaf/051af7b6-f5d8-4143-a281-71fac1ecad55/scratchpad/exp/env.sh"
cd "$SPECS"; CTX="$1"; LOG="$2"; FEAT="${3:-001-cancel-refund}"
wait_net() {
  for k in $(seq 1 60); do
    a=$(curl -sS -m 10 -o /dev/null -w "%{http_code}" https://api.business.githubcopilot.com/ 2>/dev/null)
    b=$(curl -sS -m 10 -o /dev/null -w "%{http_code}" https://api.github.com/ 2>/dev/null)
    case "$a" in 200|401|404) [ "$b" = "200" ] && return 0;; esac
    sleep 15
  done; return 1
}
for i in 1 2 3 4 5 6 7 8; do
  wait_net || { echo "attempt $i: network never recovered" >> "$LOG.attempts"; exit 98; }
  if [ -n "$APP_REPO" ]; then SRC=(--app-repo "$APP_REPO"); else SRC=(--github-apps); fi
  "$SPECS/.venv/Scripts/python.exe" "$EXP/i2s_gate.py" gate run "specs/$FEAT" --context "$CTX" --profile "$CTX/i2s.profile.yaml" --surface copilot "${SRC[@]}" --workers 4 > "$LOG" 2>&1; rc=$?
  if grep -q -E "^(error|refused):" "$LOG" && grep -q -E "Failed to load models|Model catalog|TLS handshake|handshake|source lookup failed|timed out connecting|unexpected EOF|dns error" "$LOG"; then
    echo "attempt $i: network error, retrying" >> "$LOG.attempts"; sleep $((i*10)); continue
  fi
  echo "attempt $i: finished rc=$rc" >> "$LOG.attempts"; exit $rc
done
echo "gave up after 8 attempts" >> "$LOG.attempts"; exit 99
