# Reproducible benchmark commands (copy/paste)

This repo exposes an MCP tool (RLM) and a token benchmark script that compares:
- **Baseline one-shot**: shove all ingested context into a single call
- **RLM recursive**: MCP tool that probes + recurses

OpenRouter is OpenAI-compatible at: `https://openrouter.ai/api/v1`. (See OpenRouter OpenAI SDK guide.)

---

## Prereqs

```bash
# in repo root
uv sync
export OPENROUTER_API_KEY="...your key..."
# Optional (adds headers OpenRouter recommends / some providers use):
export OPENROUTER_HTTP_REFERER="http://localhost"
export OPENROUTER_X_TITLE="context-unlimited-bench"
```

---

## Start the MCP server (stdio)

```bash
uv run context_unlimited/server.py
```

---

## Baseline vs RLM token benchmark (OpenRouter)

### Candidate models (good + relatively inexpensive)

* `qwen/qwen-2.5-coder-32b-instruct` (32k context)
* `google/gemini-2.0-flash-001`
* `google/gemini-2.0-flash-lite-001`

> Note: model availability/providers can vary on OpenRouter. These IDs are the canonical OpenRouter model IDs.

---

### Run the benchmark (exact commands)

#### 1) Qwen2.5-Coder-32B-Instruct

```bash
uv run python bench/bench_tokens.py \
  --query "Find all provider presets and required env vars. Return JSON." \
  --globs "context_unlimited/**/*.py" "schemas/*.json" \
  --provider_preset openrouter \
  --model qwen/qwen-2.5-coder-32b-instruct \
  --environment local \
  --dump-dir /tmp/bench_openrouter_qwen25coder32b
```

#### 2) Gemini 2.0 Flash

```bash
uv run python bench/bench_tokens.py \
  --query "Find all provider presets and required env vars. Return JSON." \
  --globs "context_unlimited/**/*.py" "schemas/*.json" \
  --provider_preset openrouter \
  --model google/gemini-2.0-flash-001 \
  --environment local \
  --dump-dir /tmp/bench_openrouter_gemini_flash
```

#### 3) Gemini 2.0 Flash Lite

```bash
uv run python bench/bench_tokens.py \
  --query "Find all provider presets and required env vars. Return JSON." \
  --globs "context_unlimited/**/*.py" "schemas/*.json" \
  --provider_preset openrouter \
  --model google/gemini-2.0-flash-lite-001 \
  --environment local \
  --dump-dir /tmp/bench_openrouter_gemini_flash_lite
```

---

## Mechanically verifiable tests (no vibes)

### A) Gold env-var extraction

```bash
uv run python bench/mech/envvar_gold.py \
  --globs "context_unlimited/**/*.py" \
  --out /tmp/gold_envvars.json
jq '.env_vars' /tmp/gold_envvars.json
```

### B) Use the gold file as a scoring target

1. Run an LLM query benchmark that asks for *only* JSON array of env vars
2. Compare predicted set vs gold set (precision/recall/F1)

(See `bench/mech/` scripts if present.)
