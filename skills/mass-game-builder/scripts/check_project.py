#!/usr/bin/env python3
"""Check a project against the mass-game-builder standard (same rules as game-builder). Exit 1 if any ERROR.

usage: check_project.py <project-root>
ERROR = breaks a hard rule.  WARN = look at it, justify it with a comment, or fix it.
Long files and functions are only WARNs (minimal-code: they prompt a question, they are not limits).
A script that builds level geometry in code is an ERROR unless its header names a DECISIONS row (D-###).
"""
import pathlib, re, sys

# ---- tunables ----
FILE_ASK, FUNC_ASK = 300, 30      # a longer file/function gets a WARN ("is this two kinds of work?"), never an ERROR
MAX_AUTOLOADS = 3
ENV_LIMIT = 8                     # node/mesh creation points in one script before it counts as "builds an environment"
LOOP_WEIGHT = 8                   # one creation inside a loop already counts as this many
EXEMPT_ROW = re.compile(r"\bD-\d+")   # a DECISIONS row named in the first header lines exempts a file
ENV_PATTERN = re.compile(r"\b(MeshInstance3D|StaticBody3D|RigidBody3D|AnimatableBody3D|Area3D|CollisionShape3D|CollisionPolygon3D|CSG\w+|"
                         r"ArrayMesh|SurfaceTool|BoxMesh|PlaneMesh|CylinderMesh|SphereMesh|CapsuleMesh|PrismMesh|QuadMesh|"
                         r"BoxShape3D|ConcavePolygonShape3D|ConvexPolygonShape3D)\.new\(|add_surface_from_arrays\(")
DOCS = ["GAME_VISION.md", "STYLE_BIBLE.md", "DECISIONS.md", "CREDITS.md", "TOOLCHAIN.md"]
ASSET_EXT = {".glb", ".gltf", ".ogg", ".wav", ".mp3", ".png", ".jpg", ".svg"}
SKIP = {".godot", "addons", ".git", "evidence"}

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
errors, warns = [], []
def err(m): errors.append(m)
def warn(m): warns.append(m)

def files(ext):
    return [p for p in root.rglob(f"*{ext}") if not (set(p.relative_to(root).parts) & SKIP)]

# 1. required docs
for d in DOCS:
    p = root / "_project" / d
    if not p.exists():
        err(f"missing _project/{d}")
    elif "<<FILL" in p.read_text():
        warn(f"_project/{d} still has <<FILL>> placeholders")
for d in ["ARCHITECTURE.md", "README.md"]:
    if not (root / d).exists():
        err(f"missing {d}")

# 2. autoload cap
pg = root / "project.godot"
if not pg.exists():
    err("no project.godot")
else:
    m = re.search(r"\[autoload\](.*?)(\n\[|\Z)", pg.read_text(), re.S)
    n = len([l for l in (m.group(1).splitlines() if m else []) if "=" in l])
    if n > MAX_AUTOLOADS:
        err(f"{n} autoloads (max {MAX_AUTOLOADS}: Events, State, Net)")

def in_loop(lines, i):
    """True if line i sits inside a for/while (looks outward by indentation)."""
    indent = len(lines[i]) - len(lines[i].lstrip())
    for j in range(i - 1, max(i - 60, -1), -1):
        s = lines[j].strip()
        if not s or s in ("{", "}", "};"):
            continue
        ind = len(lines[j]) - len(lines[j].lstrip())
        if ind < indent:
            if re.match(r"(for|while)\b", s):
                return True
            indent = ind
    return False

# 3. scripts: header, long files and functions (asks), levels built by script
for p in files(".gd"):
    rel = p.relative_to(root)
    lines = p.read_text().splitlines()
    first = next((l for l in lines if l.strip()), "")
    head = "\n".join(lines[:10])
    is_test = rel.parts[0] == "tests"
    if not first.startswith("#"):
        err(f"{rel}: no header comment (WHAT / TALKS TO / EDIT HERE)")
    elif not is_test:
        if "WHAT" not in head: warn(f"{rel}: header lacks a WHAT: line")
        if "EDIT HERE" not in head: warn(f"{rel}: header lacks an EDIT HERE: line")
    if len(lines) > FILE_ASK and not (re.search(r"WHY LONG", head) or EXEMPT_ROW.search(head)):
        warn(f"{rel}: {len(lines)} lines. Is this two kinds of work? Split along that line, or say why in the header ('# WHY LONG:' or a D-### row)")
    if is_test:
        continue
    hits = sum(LOOP_WEIGHT if in_loop(lines, i) else 1 for i, l in enumerate(lines)
               if not l.strip().startswith("#") and ENV_PATTERN.search(l))
    if hits >= ENV_LIMIT and not EXEMPT_ROW.search(head):
        err(f"{rel}: builds level geometry in code ({hits} node/mesh creation points). Make it a saved scene or Blender model "
            f"(standard.md section 6), or name a DECISIONS row (D-###) in its header")
    start = None
    for i, l in enumerate(lines + ["end"]):
        top = l and not l[0].isspace() and not l.startswith("#")
        if top and start is not None:
            body = [x for x in lines[start[1]:i] if x.strip() and not x.strip().startswith("#")]
            if len(body) > FUNC_ASK + 1:
                warn(f"{rel}: func {start[0]}() is {len(body)-1} lines. Fine if it reads straight down; otherwise split or simplify")
            start = None
        if l.startswith("func ") or l.startswith("static func "):
            start = (re.sub(r"^(static )?func (\w+).*", r"\2", l), i)

# 4. folders documented
arch = (root / "ARCHITECTURE.md").read_text() if (root / "ARCHITECTURE.md").exists() else ""
for d in sorted(p for p in root.iterdir() if p.is_dir() and p.name not in SKIP and not p.name.startswith(".")):
    if f"`{d.name}/" not in arch and d.name != "_project":
        warn(f"folder {d.name}/ is not described in ARCHITECTURE.md")

# 5. credits coverage
assets = [p for ext in ASSET_EXT for p in files(ext) if p.relative_to(root).parts[0] not in ("_project", "shared")]
credits = (root / "_project" / "CREDITS.md")
rows = len([l for l in credits.read_text().splitlines() if l.startswith("|")]) - 2 if credits.exists() else 0
if assets and rows < 1:
    warn(f"{len(assets)} asset files but CREDITS.md has no rows (log source + license for each)")

print(f"Checked {root}: {len(files('.gd'))} scripts, {len(assets)} assets")
for e in errors: print("ERROR:", e)
for w in warns:  print("WARN: ", w)
if not errors and not warns: print("All good.")
sys.exit(1 if errors else 0)
