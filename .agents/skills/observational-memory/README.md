# Observational Memory Skill (prompt-exact)

Portable, prompt-exact reproduction of Mastra's Observational Memory:

- **Observer**: extracts observations from conversation slices.
- **Reflector**: compresses/rewrites an observation list.

## Variants
- `current` (default)
- `condensed`
- `legacy`

Observer system prompt also supports `multi_thread=true`.

## Usage (provider-agnostic)
1) Compile system prompt (variant + optional multi-thread).
2) Build user prompt (inputs).
3) Call your LLM with (system, user).
4) Parse output with provided parsers.

## Python helper
From repo root (with `.agents/skills/observational-memory/python` on `PYTHONPATH`):

```bash
PYTHONPATH=.agents/skills/observational-memory/python uv run python -m om_skill observe --variant current --input conversation.json
PYTHONPATH=.agents/skills/observational-memory/python uv run python -m om_skill reflect --variant current --observations observations.txt --level 1
```

Or run the module directly from the skill:

```bash
cd .agents/skills/observational-memory/python && uv run python om_skill.py observe --variant current --input /path/to/conversation.json
```

## File layout
- `prompts/observer/` — observer extraction, guidelines, output format, system templates (single + multi).
- `prompts/reflector/` — reflector system template and compression guidance levels 1/2.
- `python/om_skill.py` — compilation, builders, parsers, CLI.
- `schemas/` — JSON schemas for observer/reflector outputs.

## IO contracts
- `parse_observer_output(text)` → `{ observations[], current_task?, suggested_response? }`
- `parse_reflector_output(text)` → `{ observations[], suggested_response? }`
- `optimize_observations_for_context(text)` → trimmed string
- `validate_compression(output_observations, max_observations?)` → `(ok: bool, errors: list)`
