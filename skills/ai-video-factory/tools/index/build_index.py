#!/usr/bin/env python3
"""Index and diagram generator for the ai-video-factory package.

Walks the package and writes:
  INDEX.md                 file index, tool function index, folder graph (Mermaid), pipeline table
  diagrams/pipeline.svg    the Abstract pipeline with model owner per stage and the human gates
  diagrams/folders.mmd     folder-level dependency graph (Mermaid source)

Standard library only. Re-run after any change: the index is generated, never hand-edited.
Usage: build_index.py [--root .] [--channel-stages formats/documentary-long-form/stages.json]
"""
import argparse, ast, collections, json, os, re, sys

# Pipeline stages for the Abstract channel. Owner is the model that does the work; GATE marks a human decision.
STAGES = [
    ("0", "Intake", "Sonnet", "owner approves topic"),
    ("1", "Research and sources", "Sonnet", ""),
    ("2", "Fact verification", "Sonnet", ""),
    ("3", "Topic novelty check", "Sonnet", ""),
    ("4", "Outline", "Sonnet", ""),
    ("5", "Analogy layer and scene design", "Opus", ""),
    ("6", "Camera plan", "Opus", ""),
    ("7", "Script", "Sonnet", ""),
    ("8", "Screen elements and scene scripts", "Sonnet", ""),
    ("9", "Model generation and Blender build", "Opus", ""),
    ("10", "Voice and word timings", "Sonnet", ""),
    ("11", "Render and assembly", "Sonnet", "owner approves cut"),
    ("12", "Visual and camera QA", "Opus", ""),
    ("13", "Metadata and release ledger", "Sonnet", "owner approves publish"),
]
OWNER_FILL = {"Opus": "#e9dcf7", "Sonnet": "#d9e8fb"}


def md_title(path):
    for ln in open(path, encoding="utf8", errors="ignore"):
        if ln.startswith("# "):
            return ln[2:].strip()[:90]
    return os.path.basename(path)


def py_functions(path):
    try:
        tree = ast.parse(open(path, encoding="utf8", errors="ignore").read())
    except SyntaxError:
        return []
    out = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            doc = (ast.get_docstring(node) or "").strip().splitlines()
            out.append((node.name, doc[0] if doc else ""))
    return out


def folder_edges(root, files):
    edges = collections.Counter()
    link = re.compile(r"\]\(([^)\s#]+)\)|`((?:styles|formats|channels|sources|references|toolkit|tools|subskills|scripts)/[A-Za-z0-9_./-]+)`")
    for f in files:
        if not f.endswith(".md"):
            continue
        src = top(f)
        for a, b in link.findall(open(os.path.join(root, f), encoding="utf8", errors="ignore").read()):
            tgt = (a or b).strip()
            if tgt.startswith(("http", "#")):
                continue
            t = top(os.path.normpath(os.path.join(os.path.dirname(f), tgt)) if a else tgt)
            if t and t != src and t in {top(x) for x in files}:
                edges[(src, t)] += 1
    return edges


def top(path):
    parts = path.replace("\\", "/").split("/")
    return parts[0] if len(parts) > 1 else "(root)"


def mermaid(edges):
    lines = ["graph LR"]
    names = {}
    for (a, b), n in sorted(edges.items()):
        ia = names.setdefault(a, f"n{len(names)}")
        ib = names.setdefault(b, f"n{len(names)}")
        lines.append(f'  {ia}["{a}"] -->|{n}| {ib}["{b}"]')
    return "\n".join(lines) + "\n"


def pipeline_svg(stages):
    cols, w, h, gap = 7, 150, 74, 26
    rows = (len(stages) + cols - 1) // cols
    W = cols * (w + gap) + 40
    H = rows * (h + 70) + 120
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, sans-serif">',
           '<rect width="100%" height="100%" fill="#ffffff"/>',
           '<text x="20" y="32" font-size="18" font-weight="bold">Abstract pipeline: owner per stage (Opus = complex, Sonnet = classical)</text>',
           '<text x="20" y="54" font-size="12" fill="#444">Amber = human gate. Arrows show the order of stages; each stage writes its file before the next starts.</text>']
    pos = {}
    for i, (sid, name, owner, gate) in enumerate(stages):
        r, c = divmod(i, cols)
        x, y = 20 + c * (w + gap), 80 + r * (h + 70)
        pos[sid] = (x, y)
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{OWNER_FILL[owner]}" stroke="#333" stroke-width="1"/>')
        out.append(f'<text x="{x+8}" y="{y+20}" font-size="12" font-weight="bold">{sid}. {name}</text>')
        out.append(f'<text x="{x+8}" y="{y+40}" font-size="11" fill="#222">owner: {owner}</text>')
        if gate:
            out.append(f'<rect x="{x+8}" y="{y+h-22}" width="{w-16}" height="16" rx="4" fill="#f7c948"/>')
            out.append(f'<text x="{x+12}" y="{y+h-10}" font-size="10">GATE: {gate}</text>')
    for (sid, _, _, _), (sid2, _, _, _) in zip(stages, stages[1:]):
        x1, y1 = pos[sid]; x2, y2 = pos[sid2]
        if y1 == y2:
            out.append(f'<line x1="{x1+w}" y1="{y1+h/2}" x2="{x2}" y2="{y2+h/2}" stroke="#555" marker-end="url(#a)"/>')
        else:
            out.append(f'<path d="M{x1+w/2},{y1+h} L{x1+w/2},{y1+h+30} L{x2+w/2},{y1+h+30} L{x2+w/2},{y2}" fill="none" stroke="#555" marker-end="url(#a)"/>')
    out.insert(3, '<defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#555"/></marker></defs>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    # Prune local caches before traversal. A Graft index can sit below any folder.
    files = []
    for folder, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith(".")
                   and d not in {"graft", "__pycache__", "node_modules"}]
        for name in names:
            if name.startswith(".") or name.endswith((".pyc", ".pyo")):
                continue
            rel = os.path.relpath(os.path.join(folder, name), root).replace(os.sep, "/")
            if not rel.startswith(("diagrams/", "INDEX.md", "tests/")):
                files.append(rel)
    files.sort()
    md = [f for f in files if f.endswith(".md")]
    py = [f for f in files if f.endswith(".py")]

    lines = ["# Index (generated by tools/index/build_index.py; do not edit by hand)", "",
             f"Files: {len(files)} total, {len(md)} Markdown, {len(py)} Python. Tools are standard library only.", "",
             "## 1. Pipeline (Abstract channel)", "", "| Stage | Name | Owner | Human gate |", "|---|---|---|---|"]
    for sid, name, owner, gate in STAGES:
        lines.append(f"| {sid} | {name} | {owner} | {gate or '-'} |")
    lines += ["", "![Pipeline](diagrams/pipeline.svg)", "", "## 2. Files by folder", ""]
    by = collections.defaultdict(list)
    for f in files:
        by[top(f)].append(f)
    for folder in sorted(by):
        lines.append(f"### {folder}")
        lines.append("| File | Title or purpose |")
        lines.append("|---|---|")
        for f in by[folder]:
            title = md_title(os.path.join(root, f)) if f.endswith(".md") else ""
            lines.append(f"| `{f}` | {title} |")
        lines.append("")
    lines += ["## 3. Tool function index", "", "| File | Function | Purpose (first docstring line) |", "|---|---|---|"]
    for f in py:
        for name, doc in py_functions(os.path.join(root, f)):
            lines.append(f"| `{f}` | `{name}` | {doc} |")
    edges = folder_edges(root, md)
    graph = mermaid(edges)
    lines += ["", "## 4. Folder graph (links between folders, counts in brackets)", "", "```mermaid", graph.rstrip(), "```", ""]
    os.makedirs(os.path.join(root, "diagrams"), exist_ok=True)
    open(os.path.join(root, "diagrams", "folders.mmd"), "w", encoding="utf8").write(graph)
    open(os.path.join(root, "diagrams", "pipeline.svg"), "w", encoding="utf8").write(pipeline_svg(STAGES))
    open(os.path.join(root, "INDEX.md"), "w", encoding="utf8").write("\n".join(lines))
    print(f"OK: INDEX.md ({len(files)} files, {sum(len(v) for v in [py])} python files), diagrams/pipeline.svg, diagrams/folders.mmd")
    return 0


if __name__ == "__main__":
    sys.exit(main())
