#!/usr/bin/env bash
# Refresh the CA analysis: inventory curl's bundle, measure what is due, commit the data.
#
# Used by the scheduled run. Safe to run by hand at any time; it is incremental, so a
# repeat run with nothing due just exits after the inventory step.
set -euo pipefail
cd "$(dirname "$0")/.."

PY="${PYTHON:-python3}"
LIMIT="${CA_LIMIT:-8}"

(cd ca-analysis && "$PY" ca_inventory.py --source curl)
(cd ca-analysis && "$PY" ct_volume.py --limit "$LIMIT" --max-children 40 --budget-minutes "${CA_BUDGET:-240}")
(cd ca-analysis && "$PY" summarize.py)

git add ca-analysis/data ca-analysis/reports reports 2>/dev/null || true
if git diff --cached --quiet; then
  echo "refresh: no data changes"
else
  git commit -q -m "data: CA snapshot $(date -u +%Y-%m-%dT%H:%MZ)"
  git push -q
  echo "refresh: committed and pushed"
fi
