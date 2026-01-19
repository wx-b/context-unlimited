#!/usr/bin/env python3
from __future__ import annotations

import argparse
import builtins
import hashlib
import io
import json
import os
import pickle
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict

def sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def read_text(path: str, max_bytes: int = 200_000) -> str:
    p = Path(path)
    data = p.read_bytes()
    if len(data) > max_bytes:
        data = data[:max_bytes]
    return data.decode("utf-8", errors="replace")

def rg(pattern: str, *paths: str) -> str:
    cmd = ["rg", "-n", pattern, *paths]
    p = subprocess.run(cmd, text=True, capture_output=True)
    if p.returncode not in (0, 1):
        raise RuntimeError(p.stderr.strip() or f"rg failed: {p.returncode}")
    return p.stdout

def load_state(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {"_meta": {"version": 1}}
    with path.open("rb") as f:
        return pickle.load(f)

def save_state(path: Path, st: Dict[str, Any]) -> None:
    tmp = path.with_suffix(".tmp")
    with tmp.open("wb") as f:
        pickle.dump(st, f)
    tmp.replace(path)

def safe_globals(state: Dict[str, Any]) -> Dict[str, Any]:
    # Minimal builtins; still powerful, but avoids accidental footguns.
    allowed_builtins = {
        "print": print,
        "len": len,
        "range": range,
        "min": min,
        "max": max,
        "sum": sum,
        "sorted": sorted,
        "set": set,
        "list": list,
        "dict": dict,
        "str": str,
        "int": int,
        "float": float,
        "bool": bool,
        "enumerate": enumerate,
        "zip": zip,
        "re": re,
    }
    g = {
        "__builtins__": allowed_builtins,
        "STATE": state,
        "sha256_text": sha256_text,
        "read_text": read_text,
        "rg": rg,
        "json": json,
        "Path": Path,
    }
    return g

def cmd_exec(state_path: Path, code: str) -> int:
    st = load_state(state_path)
    g = safe_globals(st)
    loc: Dict[str, Any] = {}

    # Capture stdout so Claude Code gets deterministic output.
    buf = io.StringIO()
    old = sys.stdout
    sys.stdout = buf
    try:
        exec(code, g, loc)  # noqa: S102
    finally:
        sys.stdout = old

    # Merge locals back into STATE under a namespace
    # Convention: user writes STATE["foo"] = ...
    save_state(state_path, st)

    out = buf.getvalue()
    if out.strip():
        sys.stdout.write(out)

    return 0

def cmd_get(state_path: Path, var: str) -> int:
    st = load_state(state_path)
    val = st.get(var)
    sys.stdout.write(json.dumps({var: val}, ensure_ascii=False, indent=2) + "\n")
    return 0

def cmd_set(state_path: Path, var: str, json_str: str) -> int:
    st = load_state(state_path)
    st[var] = json.loads(json_str)
    save_state(state_path, st)
    sys.stdout.write("ok\n")
    return 0

def cmd_reset(state_path: Path) -> int:
    if state_path.exists():
        state_path.unlink()
    sys.stdout.write("ok\n")
    return 0

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", required=True, help="Path to pickle state file")

    sub = ap.add_subparsers(dest="cmd", required=True)
    ap_exec = sub.add_parser("exec")
    ap_exec.add_argument("--code", required=True)

    ap_get = sub.add_parser("get")
    ap_get.add_argument("--var", required=True)

    ap_set = sub.add_parser("set")
    ap_set.add_argument("--var", required=True)
    ap_set.add_argument("--json", required=True)

    sub.add_parser("reset")

    ns = ap.parse_args()
    state_path = Path(ns.state)

    if ns.cmd == "exec":
        return cmd_exec(state_path, ns.code)
    if ns.cmd == "get":
        return cmd_get(state_path, ns.var)
    if ns.cmd == "set":
        return cmd_set(state_path, ns.var, ns.json)
    if ns.cmd == "reset":
        return cmd_reset(state_path)

    raise RuntimeError("unreachable")

if __name__ == "__main__":
    raise SystemExit(main())
