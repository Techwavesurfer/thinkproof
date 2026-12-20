#!/bin/sh
# Re-run the three example bibliographies against the live APIs and refresh examples/*/result.*
# Needs network access. Takes about 1-2 minutes (arXiv allows one request every 3 seconds).
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SCRIPT="$ROOT/skills/verify-before-delivery/scripts/verify_citations.py"
for ex in 01-real 02-fabricated 03-mixed 04-recent-and-obscure; do
  python3 "$SCRIPT" "$ROOT/examples/$ex/references.txt" --quiet \
    --out "$ROOT/examples/$ex/result.md" --json "$ROOT/examples/$ex/result.json"
  echo "$ex: exit $?"
done
python3 "$SCRIPT" "$ROOT/examples/03-mixed/references.txt" --offline > "$ROOT/examples/03-mixed/fallback-plan.md"
