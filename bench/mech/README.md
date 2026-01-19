# Mechanically-verifiable benchmarks (drop-in scripts)

These scripts implement the four "non-vibes" tests:

1. Exact set extraction (env vars via `os.getenv` / `os.environ.get` / `os.environ["..."]`)
2. Schema conformance checks (jsonschema)
3. Evidence-backed retrieval verification (path+excerpt+sha256)
4. Needle-in-haystack synthetic fixtures (use your existing fixture generator)

## Install deps

You already have `jsonschema` transitively in many repos. If not:

```bash
uv add jsonschema
```

## 1) Exact set extraction (env vars)

### Generate gold:

```bash
uv run python bench/mech/envvar_gold.py --globs "context_unlimited/**/*.py" --out /tmp/gold_envvars.json
```

### Run your benchmark (baseline vs RLM) with query:

```bash
QUERY="$(cat bench/mech/queries/envvars_query.txt)"
uv run python bench/bench_tokens.py --query "$QUERY" --globs "context_unlimited/**/*.py" --provider_preset openrouter --model <MODEL> --dump-dir /tmp/out
```

### Score an artifact

Pass either a `.json`, `.txt`, or a directory containing common filenames:

```bash
uv run python bench/mech/envvar_score.py --gold /tmp/gold_envvars.json --pred /tmp/out/<model>/baseline.json
uv run python bench/mech/envvar_score.py --gold /tmp/gold_envvars.json --pred /tmp/out/<model>/rlm.json
```

## 2) Schema conformance

Validate the model output against a schema:

```bash
uv run python bench/mech/schema_score.py --schema bench/mech/schemas/envvar_list.schema.json --pred /tmp/out/<model>/rlm.json --expect array
```

## 3) Evidence-backed retrieval

Ask model with:

```bash
QUERY="$(cat bench/mech/queries/evidence_query.txt)"
```

and score:

```bash
uv run python bench/mech/evidence_verify.py --repo-root . --pred /tmp/out/<model>/rlm.json
```

## 4) Needle-in-haystack fixtures

Use your existing fixture generator + scorer:

```bash
uv run python bench/fixtures/fixture_gen.py --out-dir /tmp/rlm_fixture --seed 1337
# run benchmarks with globs/query from /tmp/rlm_fixture
uv run python bench/fixtures/fixture_score.py --gold /tmp/rlm_fixture/gold.json --output /tmp/out/<model>/rlm.json
```
