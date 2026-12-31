# FILE: check_discipline.py
# WHAT: Checks every Python file against architecture-rules.json and the map in ARCHITECTURE.md.
# ROLE: tools
# TALKS TO: ../architecture-rules.json, ../ARCHITECTURE.md
# EDIT HERE: never weaken a check to make it pass; change the contract and log it in DECISIONS.md.
# Limits: Python only. "Called once" counts names in one file, so it cannot see calls from other files.

# ===== 1. SETUP: imports, settings, connections, tools =====
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES = json.loads((ROOT / "architecture-rules.json").read_text("utf-8"))
BANNERS = ["# ===== 1. SETUP", "# ===== 2. FUNCTIONS", "# ===== 3. RUN"]
CHANGES = {"append", "add", "update", "pop", "clear", "extend", "remove", "insert", "setdefault"}

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def header_of(lines):
    fields = {}
    for line in lines:
        if not line.startswith("#"):
            break
        found = re.match(r"# ([A-Z ]+): (.*)", line)
        if found:
            fields[found.group(1)] = found.group(2)
    return fields


# SPLIT: one check per function keeps each under the cap
def local_imports(tree, modules):
    return {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import)
            for alias in node.names if alias.name in modules}


# SPLIT: one check per function keeps each under the cap
def check_header(path, header, imported, modules, errors):
    role = path.parent.name
    for key in ("WHAT", "ROLE", "TALKS TO"):
        if key not in header:
            errors.append(f"{path.name}:1 header lacks {key}")
    if header.get("ROLE", role) != role:
        errors.append(f"{path.name}:1 ROLE says {header['ROLE']} but the folder is {role}")
    spec = RULES["roles"][role]
    for name in imported:
        if modules[name] not in spec["may_import"]:
            errors.append(f"{path.name}: {role} may not import {name} ({modules[name]})")
    if spec.get("relaxed"):
        return
    listed = {name for name in re.findall(r"(\w+)\.py", header.get("TALKS TO", "")) if name in modules}
    if listed != imported:
        errors.append(f"{path.name}:1 TALKS TO lists {sorted(listed)} but imports {sorted(imported)}")


# SPLIT: one check per function keeps each under the cap
def check_order(path, lines, tree, errors):
    marks = [next((number for number, line in enumerate(lines, 1) if line.startswith(banner)), 0)
             for banner in BANNERS]
    if 0 in marks or marks != sorted(marks):
        errors.append(f"{path.name}:1 the three banners are missing or out of order")
        return
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)) and node.lineno > marks[1]:
            errors.append(f"{path.name}:{node.lineno} import after SETUP")
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not marks[1] < node.lineno < marks[2]:
            errors.append(f"{path.name}:{node.lineno} {node.name} is declared outside FUNCTIONS")


# SPLIT: one check per function keeps each under the cap
def check_changing_values(path, tree, errors):
    """A module-level value that any function writes to is shared changing state."""
    top = {target.id for node in tree.body if isinstance(node, ast.Assign)
           for target in node.targets if isinstance(target, ast.Name)}
    inside = [node for function in ast.walk(tree) if isinstance(function, ast.FunctionDef)
              for node in ast.walk(function)]
    for node in inside:
        written = None
        if isinstance(node, ast.Global):
            written = node.names[0]
        elif isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Store):
            written = getattr(node.value, "id", None)
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in CHANGES:
            written = getattr(node.func.value, "id", None)
        if written in top:
            errors.append(f"{path.name}:{node.lineno} module-level value {written} is changed at run time")


# SPLIT: one check per function keeps each under the cap
def exported_names(sources):
    """module.function references anywhere, so a function used by another file is not "called once"."""
    return {(node.value.id, node.attr) for path in sources for node in ast.walk(ast.parse(path.read_text("utf-8")))
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)}


# SPLIT: one check per function keeps each under the cap
def check_functions(path, lines, tree, warnings, exported):
    cap = RULES["limits"]["function_lines"]
    uses = [node.id for node in ast.walk(tree) if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)]
    calls = [node.func.id for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)]
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef):
            continue
        above = lines[node.lineno - 2] if node.lineno > 1 else ""
        body = node.body[1:] if ast.get_docstring(node) else node.body
        length = node.end_lineno - body[0].lineno + 1 if body else 0
        if length > cap and "WHY LONG" not in above:
            warnings.append(f"{path.name}:{node.lineno} {node.name} is {length} lines (cap {cap})")
        passed_around = uses.count(node.name) > calls.count(node.name) or (path.stem, node.name) in exported
        if calls.count(node.name) == 1 and not passed_around and "SPLIT:" not in above and node.name != "parser":
            warnings.append(f"{path.name}:{node.lineno} {node.name} is called once and has no SPLIT: reason")


# SPLIT: one check per function keeps each under the cap
def check_name(path, errors):
    names = RULES["names"]
    for word in path.stem.split("_"):
        short = len(word) < names["min_word_length"] and word not in names["allowed_short_words"]
        if word in names["banned_words"] or (short and word != "to"):
            errors.append(f"{path.name}:1 the file name contains '{word}', banned or abbreviated")


# SPLIT: one check per function keeps each under the cap
def check_file(path, modules, errors, warnings, exported):
    source = path.read_text("utf-8")
    lines, tree = source.splitlines(), ast.parse(source)
    header = header_of(lines)
    check_name(path, errors)
    check_header(path, header, local_imports(tree, modules), modules, errors)
    if len(lines) > RULES["limits"]["file_lines"] and "WHY LONG" not in header:
        warnings.append(f"{path.name}:1 {len(lines)} lines and no WHY LONG")
    role = path.parent.name
    if RULES["roles"][role].get("relaxed"):
        return
    check_order(path, lines, tree, errors)
    check_changing_values(path, tree, errors)
    check_functions(path, lines, tree, warnings, exported)
    for number, line in enumerate(lines, 1):
        for pattern in RULES["forbidden_by_role"].get(role, []):
            if not line.lstrip().startswith("#") and pattern in line:
                errors.append(f"{path.name}:{number} '{pattern}' is forbidden in {role}")


# SPLIT: one check per function keeps each under the cap
def check_map(sources, errors):
    path = ROOT / "ARCHITECTURE.md"
    if not path.exists():
        errors.append("ARCHITECTURE.md is missing")
        return
    text = path.read_text("utf-8")
    for source in sources:
        if f"`{source.relative_to(ROOT).as_posix()}`" not in text:
            errors.append(f"ARCHITECTURE.md does not list {source.relative_to(ROOT).as_posix()}")
    for named in re.findall(r"`((?:scripts|assets|references|tests|tools|benchmarks)/[^`<>* ]+\.\w+)`", text):
        if not (ROOT / named).exists():
            errors.append(f"ARCHITECTURE.md names a path that does not exist: {named}")

# ===== 3. RUN: what executes when this file is used =====
if __name__ == "__main__":
    sources = sorted(path for path in ROOT.rglob("*.py") if "__pycache__" not in path.parts)
    if "--map" in sys.argv:
        for path in sources:
            print(f"{path.relative_to(ROOT).as_posix():40} {header_of(path.read_text('utf-8').splitlines()).get('WHAT')}")
        raise SystemExit
    problems, notes = [], []
    outside = [path for path in sources if path.parent.name not in RULES["roles"]]
    problems += [f"{path.relative_to(ROOT)}: not inside a declared role folder" for path in outside]
    inside = [path for path in sources if path not in outside]
    owned = {path.stem: path.parent.name for path in inside}
    exported = exported_names(inside)
    for path in inside:
        check_file(path, owned, problems, notes, exported)
    check_map(inside, problems)
    for line in problems:
        print("ERROR", line)
    for line in notes:
        print("WARN ", line)
    print(f"{len(inside)} files, {len(problems)} errors, {len(notes)} warnings")
    raise SystemExit(1 if problems else 0)
