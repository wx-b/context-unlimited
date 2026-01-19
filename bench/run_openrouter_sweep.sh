#!/usr/bin/env bash
set -euo pipefail

: "${OPENROUTER_API_KEY:?OPENROUTER_API_KEY must be set}"

QUERY='Find all provider presets and required env vars. Return JSON.'
GLOBS=( "context_unlimited/**/*.py" "schemas/*.json" )
PRESET="openrouter"
ENVIRONMENT="${ENVIRONMENT:-local}"

MODELS=(
  "qwen/qwen-2.5-coder-32b-instruct"
  "google/gemini-2.0-flash-001"
  "google/gemini-2.0-flash-lite-001"
)

for model in "${MODELS[@]}"; do
  safe_name="$(echo "$model" | tr '/:' '__')"
  dump="/tmp/bench_openrouter_${safe_name}"
  echo
  echo "==> Running model: ${model}"
  uv run python bench/bench_tokens.py \
    --query "${QUERY}" \
    --globs "${GLOBS[@]}" \
    --provider_preset "${PRESET}" \
    --model "${model}" \
    --environment "${ENVIRONMENT}" \
    --dump-dir "${dump}"
done

echo
echo "Done. Dumps under /tmp/bench_openrouter_*"
