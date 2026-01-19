# Deterministic Probing: Copy/Paste Patterns

## Reset REPL state
```bash
python -u integrations/claude_code/rlm_runner.py reset
```

## Example: extract env vars referenced via os.getenv in context_unlimited/**/*.py (AST-based)

```bash
python -u integrations/claude_code/rlm_runner.py exec --code '
import ast
from pathlib import Path

def getenv_strings(py: str):
    t = ast.parse(py)
    out = []
    for n in ast.walk(t):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
            if n.func.attr == "getenv" and isinstance(n.func.value, ast.Name) and n.func.value.id == "os":
                if n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
                    out.append(n.args[0].value)
    return out

envs=set()
occ=[]
for p in Path("context_unlimited").rglob("*.py"):
    txt=p.read_text(errors="replace")
    for v in getenv_strings(txt):
        envs.add(v)
        occ.append({"path": str(p), "env": v})
STATE["envvar_gold"]={"env_vars": sorted(envs), "occurrences": occ}
print("ok")
'
python -u integrations/claude_code/rlm_runner.py get --var envvar_gold
```
