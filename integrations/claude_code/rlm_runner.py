#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

STATE_DIR = Path(".context_unlimited")
STATE_DIR.mkdir(exist_ok=True)
STATE_PATH = STATE_DIR / "repl_state.pkl"

REPL = Path(__file__).with_name("rlm_repl.py")

def run_repl(args: list[str]) -> int:
    cmd = [sys.executable, "-u", str(REPL), "--state", str(STATE_PATH), *args]
    p = subprocess.run(cmd, text=True)
    return p.returncode

def main() -> int:
    ap = argparse.ArgumentParser(description="Persistent REPL runner (Claude Code integration)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    ap_exec = sub.add_parser("exec", help="Execute Python code in persistent REPL state")
    ap_exec.add_argument("--code", required=True, help="Python code to execute")

    ap_get = sub.add_parser("get", help="Get a variable from state as JSON")
    ap_get.add_argument("--var", required=True)

    ap_set = sub.add_parser("set", help="Set a variable in state from JSON")
    ap_set.add_argument("--var", required=True)
    ap_set.add_argument("--json", required=True)

    ap_reset = sub.add_parser("reset", help="Reset state")

    ns = ap.parse_args()

    if ns.cmd == "exec":
        return run_repl(["exec", "--code", ns.code])
    if ns.cmd == "get":
        return run_repl(["get", "--var", ns.var])
    if ns.cmd == "set":
        return run_repl(["set", "--var", ns.var, "--json", ns.json])
    if ns.cmd == "reset":
        return run_repl(["reset"])

    raise RuntimeError("unreachable")

if __name__ == "__main__":
    raise SystemExit(main())
