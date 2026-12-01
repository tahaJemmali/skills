#!/usr/bin/env bash
# Check one journey model: the rules first, then every road to an honest end.
#
#   journey.sh path/to/Journey.tla [path/to/Config.cfg]
#
# Rules: runs TLC once per INVARIANT in the config (what the user must never be shown), so
#        every broken rule is reported with the shortest road to it, not only the first.
# Roads: runs TLC once more without the rules, so it explores everything, writes the full
#        state graph, and hands it to walk.py, which finds the states with no way out and
#        the states that wait on someone else.
#
# A broken rule never hides a dead end. Needs Java 11+ and python3.
#
# Exit code: 0 = nothing found, 1 = a broken rule or a state with no way out,
#            2 = the spec does not run (fix the model, that is not a finding).
set -uo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
if [ $# -lt 1 ]; then
  echo "usage: journey.sh path/to/Journey.tla [path/to/Config.cfg]" >&2
  exit 2
fi
spec="$1"
dir="$(cd "$(dirname "$spec")" && pwd)"
mod="$(basename "$spec" .tla)"
cfg="${2:-$dir/$mod.cfg}"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
found=0
# One worker: the models are small, and the same model then prints the same roads every run.
export TLC_WORKERS="${TLC_WORKERS:-1}"

grep -vE '^[[:space:]]*(INVARIANTS?|PROPERTY|PROPERTIES)([[:space:]]|$)' "$cfg" >"$tmp/Walk.cfg"
rules="$(grep -E '^[[:space:]]*INVARIANTS?[[:space:]]' "$cfg" | sed -E 's/^[[:space:]]*INVARIANTS?//' | tr -s ' \t' '\n' | grep -v '^$' || true)"

echo "== RULES ($(basename "$cfg")) =="
if [ -z "$rules" ]; then
  echo "  no INVARIANT in the config: nothing says what the user must never be shown."
fi
# One run per rule, so every broken rule is reported, not only the first TLC meets.
for rule in $rules; do
  { cat "$tmp/Walk.cfg"; echo "INVARIANT $rule"; } >"$tmp/Rule.cfg"
  "$here/tlc.sh" "$dir/$mod.tla" "$tmp/Rule.cfg" -deadlock >"$tmp/rules.log" 2>&1
  rc=$?
  if [ $rc -eq 0 ]; then
    echo "  holds: $rule"
  elif [ $rc -eq 12 ]; then
    found=1
    # short steps; fall back to TLC's own trace if it cannot be read
    python3 "$here/walk.py" --rule-trace "$tmp/rules.log" --spec "$dir/$mod.tla" ||
      awk '/^Error: /{p=1} /states generated/{p=0} p' "$tmp/rules.log" | sed 's/^/  /'
  else
    cat "$tmp/rules.log"
    echo "journey.sh: the spec did not run (TLC exit $rc). Fix the model first." >&2
    exit 2
  fi
done

echo
echo "== ROADS =="
"$here/tlc.sh" "$dir/$mod.tla" "$tmp/Walk.cfg" -deadlock -dump dot,actionlabels "$tmp/graph" >"$tmp/walk.log" 2>&1
rc=$?
if [ $rc -ne 0 ] || [ ! -s "$tmp/graph.dot" ]; then
  cat "$tmp/walk.log"
  echo "journey.sh: could not write the state graph (TLC exit $rc)." >&2
  exit 2
fi
python3 "$here/walk.py" "$tmp/graph.dot" --spec "$dir/$mod.tla"
wrc=$?
[ $wrc -eq 2 ] && exit 2
[ $wrc -ne 0 ] && found=1
exit $found
