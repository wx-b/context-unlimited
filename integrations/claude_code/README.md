# Claude Code Integration

This integration provides **context-unlimited RLM-style reasoning** inside **Claude Code** using your existing Claude plan.

## Capabilities

- **Stateful Probing**: A persistent local Python REPL (`rlm_repl.py`) for maintaining state across multiple files or log scans.
- **RLM Workflows**: A Claude Code skill and command (`/context-unlimited`) that automates the probe → recurse → synthesize loop.
- **Plan-friendly**: Performs repo-wide analysis using local tools, keeping your context usage focused on synthesis rather than ingestion.

## Install

From the repo root:

```bash
mkdir -p .claude/skills .claude/commands integrations/claude_code/fixtures
# Follow the setup instructions in AGENTS.md to populate these paths.
```

## Usage

In Claude Code, you can run:

```
/context-unlimited "Find all provider presets and required env vars. Return JSON."
```

Or for a custom workflow:

```
/context-unlimited "Analyze how authentication flows through the provider layer."
```

## Security & Reliability

*   **Local Execution**: The REPL runs locally. It can read files and execute Python in your environment.
*   **Non-destructive**: The integrated skills are instructed to perform analysis only and avoid modifying your source code.
*   **Sandboxing**: For enhanced security, run Claude Code within a sandboxed environment if supported by your configuration.
