#!/usr/bin/env bash
# Runs every check and prints one line per passing check, full output only for failures.
# Usage: scripts/verify.sh [--fast]   (--fast skips the e2e tests)
set -uo pipefail
cd "$(dirname "$0")/.."

checks=(
  "lint|uv run ruff check ."
  "format|uv run ruff format --check ."
  "types|uv run pyright"
  "unit|uv run pytest -q"
)
if [[ "${1:-}" != "--fast" ]]; then
  checks+=("e2e|uv run pytest e2e -q")
fi

failed=0
for check in "${checks[@]}"; do
  name="${check%%|*}"
  command="${check#*|}"
  if output=$($command 2>&1); then
    echo "ok    $name"
  else
    echo "FAIL  $name: $command"
    echo "$output" | tail -n 40
    failed=1
  fi
done

if [[ $failed -eq 0 ]]; then
  echo "verify: green"
else
  echo "verify: red"
fi
exit $failed
