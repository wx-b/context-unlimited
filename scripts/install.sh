#!/bin/bash
set -e

echo "=== Context Unlimited Onboarding ==="

# 1. Validate Python
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 not found. Please install Python 3.12+"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
if (( $(echo "$PYTHON_VERSION < 3.12" | bc -l) )); then
    echo "Error: Python 3.12+ required. Found $PYTHON_VERSION"
    exit 1
fi
echo "✓ Python $PYTHON_VERSION detected"

# 2. Check for uv
if ! command -v uv &> /dev/null; then
    echo "Hint: 'uv' not found. Installing dependencies via pip instead..."
    pip install -e .
else
    echo "✓ uv detected. Syncing dependencies..."
    uv sync
fi

# 3. Finalize
ABS_PATH=$(pwd)
echo ""
echo "=== Installation Complete ==="
echo "To use Context Unlimited in your client, use these configurations:"
echo ""
echo "--- Cursor (MCP Settings) ---"
echo "Command: uv --directory $ABS_PATH run context_unlimited/server.py"
echo ""
echo "--- Claude Code ---"
echo "claude mcp add --scope project rlm -- python3 -u $ABS_PATH/context_unlimited/server.py"
echo ""
echo "--- Codex (config.toml) ---"
echo "[context_unlimited.rlm]"
echo "command = \"python3\""
echo "args = [\"-u\", \"$ABS_PATH/context_unlimited/server.py\"]"
echo "cwd = \"$ABS_PATH\""
echo ""
echo "Run './scripts/verify.sh' to verify your environment."
