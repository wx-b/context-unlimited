# Reproducible Benchmarks (Copy/Paste)

These commands reproduce the OpenRouter sweep exactly (no placeholders except your API key).

## 0) Setup

```bash
export OPENROUTER_API_KEY="YOUR_KEY_HERE"
# Optional but recommended for OpenRouter attribution:
export OPENROUTER_HTTP_REFERER="https://github.com/<you>/<repo>"
export OPENROUTER_X_TITLE="context-unlimited-bench"
```

## 1) Start the MCP server (local)

```bash
uv run python -m context_unlimited.server
```

## 2) Run the OpenRouter sweep (exact models)

```bash
./bench/run_openrouter_sweep.sh
```

## 3) Run a single model benchmark (exact command lines)

### Model A: qwen/qwen-2.5-coder-32b-instruct

```bash
uv run python bench/bench_tokens.py \
  --query "Find all provider presets and required env vars. Return JSON." \
  --globs "context_unlimited/**/*.py" "schemas/*.json" \
  --provider_preset openrouter \
  --model qwen/qwen-2.5-coder-32b-instruct \
  --environment local \
  --dump-dir /tmp/bench_openrouter_qwen_qwen-2.5-coder-32b-instruct
```

### Model B: google/gemini-2.0-flash-001

```bash
uv run python bench/bench_tokens.py \
  --query "Find all provider presets and required env vars. Return JSON." \
  --globs "context_unlimited/**/*.py" "schemas/*.json" \
  --provider_preset openrouter \
  --model google/gemini-2.0-flash-001 \
  --environment local \
  --dump-dir /tmp/bench_openrouter_google_gemini-2.0-flash-001
```

### Model C: google/gemini-2.0-flash-lite-001

```bash
uv run python bench/bench_tokens.py \
  --query "Find all provider presets and required env vars. Return JSON." \
  --globs "context_unlimited/**/*.py" "schemas/*.json" \
  --provider_preset openrouter \
  --model google/gemini-2.0-flash-lite-001 \
  --environment local \
  --dump-dir /tmp/bench_openrouter_google_gemini-2.0-flash-lite-001
```
