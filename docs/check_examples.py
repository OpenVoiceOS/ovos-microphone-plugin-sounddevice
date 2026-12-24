"""Compare the tables and examples of README.md and docs/ with the source."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "ovos_microphone_plugin_sounddevice"
# copy of the field defaults in ovos_plugin_manager/templates/microphone.py
BASE = {"sample_rate": 16000, "sample_width": 2, "sample_channels": 1, "chunk_size": 4096}

tree = ast.parse((ROOT / PACKAGE / "__init__.py").read_text(encoding="utf-8"))
project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
(entry, target), = project["entry-points"]["opm.microphone"].items()
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and target.endswith(":" + n.name))
functions = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
methods = {n.name for n in cls.body if isinstance(n, ast.FunctionDef)}

fields = {}
for node in cls.body:
    if not isinstance(node, ast.AnnAssign) or node.target.id.startswith("_"):
        continue
    if isinstance(node.value, ast.Constant):
        fields[node.target.id] = node.value.value
# "device" has a factory: its last statement is the final fallback value
fields["device"] = functions["_default_device"].body[-1].value.value

errors = []
pages = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
texts = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in pages}


def rows(page, header):
    """Rows of each table of a page whose first header cell is `header`."""
    out, inside = [], False
    for line in texts[page].splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|"):
            inside = False
        elif cells[0] == header:
            inside = True
        elif inside and not cells[0].startswith(":"):
            out.append(cells)
    return out


def defaults(page):
    return {r[0].strip("`"): json.loads(r[1].strip("`")) for r in rows(page, "Key")}


def same(a, b):
    return type(a) is type(b) and a == b


documented = defaults("docs/configuration.md")
expected = {**fields, **BASE}
for key in sorted(expected.keys() | documented.keys()):
    if key not in expected or key not in documented or not same(expected[key], documented[key]):
        errors.append(f"configuration.md key {key}: source {expected.get(key)!r}, page {documented.get(key)!r}")
for key, value in defaults("README.md").items():
    if key not in expected or not same(expected[key], value):
        errors.append(f"README.md key {key}: source {expected.get(key)!r}, page {value!r}")
print(f"compared {len(expected)} keys and defaults")

blocksize_cap = next(n.args[1].value for n in ast.walk(cls)
                     if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "min"
                     and isinstance(n.args[1], ast.Constant))
if f"at most {blocksize_cap}" not in texts["docs/configuration.md"]:
    errors.append(f"configuration.md: blocksize cap is {blocksize_cap}")

blocks = 0
for page, text in texts.items():
    for lang, body in re.findall(r"^```(json|python)\n(.*?)^```", text, re.S | re.M):
        blocks += 1
        if lang == "json":
            mic = json.loads(body)["listener"]["microphone"]
            if mic["module"] != entry or set(mic) != {"module", entry}:
                errors.append(f"{page}: module is not {entry}")
            for key in mic.get(entry, {}):
                if key not in expected and key != "fallback_module":
                    errors.append(f"{page}: unknown key {key}")
            continue
        for node in ast.walk(ast.parse(body)):
            if isinstance(node, ast.ImportFrom) and node.module == PACKAGE:
                errors += [f"{page}: no {a.name}" for a in node.names if a.name != cls.name]
            elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) \
                    and node.value.id in ("mic", cls.name):
                if node.attr not in methods and node.attr not in expected:
                    errors.append(f"{page}: no attribute {node.attr}")
            elif isinstance(node, ast.Call) and getattr(node.func, "id", "") == cls.name:
                errors += [f"{page}: no argument {k.arg}" for k in node.keywords if k.arg not in expected]
            elif isinstance(node, ast.Dict):
                errors += [f"{page}: module is not {entry}" for k, v in zip(node.keys, node.values)
                           if k.value == "module" and v.value != entry]
print(f"compared {blocks} json and python blocks")

listed = [r[0].split("(")[0].strip("`") for r in rows("docs/python.md", "Method")]
errors += [f"python.md: no method {name}" for name in listed if name not in methods]
print(f"compared {len(listed)} methods")


def literal(node):
    if isinstance(node, ast.JoinedStr):
        return "".join(literal(v) if isinstance(v, ast.Constant) else "\0" for v in node.values)
    return node.value.replace("%s", "\0") if isinstance(node.value, str) else ""


source = [literal(n) for n in ast.walk(tree) if isinstance(n, (ast.Constant, ast.JoinedStr))]
messages = [r[0].strip("`") for r in rows("docs/troubleshooting.md", "Message")]
for message in messages:
    if not any(re.sub(r"<[a-z]+>", "\0", message) in s for s in source):
        errors.append(f"troubleshooting.md: not in source: {message}")
print(f"compared {len(messages)} messages")

index = set(re.findall(r"\]\(([a-z_]+\.md)\)", texts["docs/index.md"]))
found = {p.name for p in pages if p.parent.name == "docs" and p.name != "index.md"}
if index != found:
    errors.append(f"index.md lists {sorted(index)}, docs/ holds {sorted(found)}")
print(f"compared {len(found)} pages with the index")

for error in errors:
    print("DIFF", error)
sys.exit(1 if errors else 0)
