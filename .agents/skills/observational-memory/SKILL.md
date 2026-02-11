---
name: observational-memory
description: Prompt-exact Mastra Observational Memory (observer + reflector) packaged as a portable skill.
compatibility: cursor,opencode,claude
license: MIT
metadata:
  version: "1.0"
---

Use the **Observational Memory** skill when you need to:
- Extract structured observations from conversation threads (observer).
- Compress or reflect on an existing observation list (reflector).

**Canonical docs:** [.agents/skills/observational-memory/README.md](.agents/skills/observational-memory/README.md)

**Prompts and Python:** All prompt assets live under `.agents/skills/observational-memory/prompts/`. The Python reference implementation is `.agents/skills/observational-memory/python/om_skill.py` and provides:
- `compile_observer_system_prompt(variant, multi_thread)` / `compile_reflector_system_prompt(variant)`
- `build_observer_prompt(existing_observations, messages_to_observe, opts)` / `build_reflector_prompt(observations, opts)`
- `parse_observer_output(text)` / `parse_reflector_output(text)`
- `optimize_observations_for_context(text)` / `validate_compression(...)`

**Variants:** `current` (default), `condensed`, `legacy`. Observer supports single-thread or multi-thread mode.

**CLI (from repo root):**
```bash
PYTHONPATH=.agents/skills/observational-memory/python uv run python -m om_skill observe --variant current --input conversation.json
PYTHONPATH=.agents/skills/observational-memory/python uv run python -m om_skill reflect --variant current --observations observations.txt --level 1
```

**Schemas:** `.agents/skills/observational-memory/schemas/` (observer_output.schema.json, reflector_output.schema.json).
