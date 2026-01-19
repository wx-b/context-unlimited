# /context-unlimited

Run context-unlimited RLM-style probing over this repo with **zero API keys**.

## Usage

```
/context-unlimited "<query>"
```

Examples:

```
/context-unlimited "Return JSON array of env vars read via os.getenv in context_unlimited/**/*.py"
```

```
/context-unlimited "Find provider presets and required env vars. Return JSON."
```

## Implementation steps (agent)

1) Create a strict target output schema for the query.
2) Use local tools to extract truth:
   - `rg -n "os\\.getenv\\(" -S context_unlimited`
   - `python integrations/claude_code/rlm_runner.py exec --code '...'`
3) Store intermediate results in the REPL state.
4) Emit final JSON only.
