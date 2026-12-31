# FILE: exports.py
# WHAT: Turns a snapshot into JSON Canvas graphs, linked Markdown notes and the notebook's data.
# ROLE: rules
# TALKS TO: evaluation.py, opportunity.py
# EDIT HERE: COLUMN_ORDER, COLORS and the page sizes that keep big graphs readable.

# ===== 1. SETUP: imports, settings, connections, tools =====
import json
import re

import evaluation
import opportunity

CARD_WIDTH, CARD_HEIGHT, GAP = 300, 120, 30
# Cards per group on the overview, and per page of the full catalogue canvases.
OVERVIEW_LIMIT, PAGE_LIMIT, ROWS = 24, 80, 8
COLUMN_ORDER = ["objective", "concept", "entity", "source", "finding", "component", "opportunity",
                "hypothesis", "idea", "question", "method"]
# JSON Canvas preset colours: 1 red, 2 orange, 3 yellow, 4 green, 5 cyan, 6 purple.
COLORS = {"objective": "6", "concept": "5", "entity": "3", "finding": "4", "idea": "2", "opportunity": "2",
          "hypothesis": "6", "contradicts": "1", "supports": "4", "derived-from": "6"}
NOTE_KINDS = ["concept", "entity", "idea", "opportunity", "hypothesis"]

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

# SPLIT: the canvas card shape from the specification
def card(row, x, y):
    text = f"**{row['id']}** {row['title']}"
    if row["data"].get("state") == "rejected":
        text += f"\n\n_rejected: {row['data'].get('reason', '')}_"
    shape = {"id": row["id"], "type": "text", "text": text[:400], "x": x, "y": y,
             "width": CARD_WIDTH, "height": CARD_HEIGHT}
    if row["kind"] in COLORS:
        shape["color"] = COLORS[row["kind"]]
    return shape


def grouped_canvas(groups, edges):
    """groups: [(label, rows, hidden count)] laid out left to right; cards can never overlap."""
    nodes, left = [], 0
    for label, rows, hidden in groups:
        columns = max((len(rows) + ROWS - 1) // ROWS, 1)
        width = columns * (CARD_WIDTH + GAP) + GAP
        height = min(len(rows), ROWS) * (CARD_HEIGHT + GAP) + GAP * 2
        title = f"{label} ({len(rows) + hidden})" + (f", {hidden} more in catalogue" if hidden else "")
        nodes.append({"id": f"group-{label}-{left}", "type": "group", "label": title, "x": left, "y": 0,
                      "width": width, "height": height})
        for number, row in enumerate(rows):
            nodes.append(card(row, left + GAP + number // ROWS * (CARD_WIDTH + GAP),
                              GAP * 2 + number % ROWS * (CARD_HEIGHT + GAP)))
        left += width + GAP * 4
    shown = {node["id"] for node in nodes}
    return {"nodes": nodes, "edges": canvas_edges(edges, shown)}


# SPLIT: keeps its caller under the line cap
def canvas_edges(edges, shown):
    found = []
    for edge in edges:
        if edge["source"] in shown and edge["target"] in shown:
            line = {"id": f"{edge['source']}-{edge['relation']}-{edge['target']}", "fromNode": edge["source"],
                    "toNode": edge["target"], "label": edge["relation"]}
            if edge["relation"] in COLORS:
                line["color"] = COLORS[edge["relation"]]
            found.append(line)
    return found


# SPLIT: keeps its caller under the line cap
def degrees(snapshot):
    count = {}
    for edge in snapshot["edge"]:
        for end in (edge["source"], edge["target"]):
            count[end] = count.get(end, 0) + 1
    return count


# SPLIT: keeps its caller under the line cap
def lineage(snapshot, ident):
    """The idea, everything it descends from, its components, evidence and competitors."""
    keep, frontier = {ident}, [ident]
    while frontier:
        current = frontier.pop()
        for edge in snapshot["edge"]:
            up = edge["source"] == current and edge["relation"] in ("derived-from", "combines-with",
                                                                   "discovered-from")
            around = edge["target"] == current
            other = edge["target"] if up else edge["source"]
            if (up or around) and other not in keep and len(keep) < PAGE_LIMIT:
                keep.add(other)
                if up:
                    frontier.append(other)
    return keep


def canvases(snapshot):
    """file name -> canvas. An overview, a full catalogue in pages, and one tree per idea."""
    rank = degrees(snapshot)
    by_kind = {kind: sorted((row for row in snapshot["node"] if row["kind"] == kind),
                            key=lambda row: -rank.get(row["id"], 0)) for kind in COLUMN_ORDER}
    overview = [(kind, rows[:OVERVIEW_LIMIT], max(len(rows) - OVERVIEW_LIMIT, 0))
                for kind, rows in by_kind.items() if rows]
    found = {"graph.canvas": grouped_canvas(overview, snapshot["edge"])}
    for kind, rows in by_kind.items():
        for start in range(0, len(rows), PAGE_LIMIT) if len(rows) > OVERVIEW_LIMIT else []:
            name = f"canvas/all-{kind}-{start // PAGE_LIMIT + 1}.canvas"
            found[name] = grouped_canvas([(kind, rows[start:start + PAGE_LIMIT], 0)], snapshot["edge"])
    for kind in evaluation.SUBJECT_KINDS:
        for row in by_kind.get(kind, []):
            keep = lineage(snapshot, row["id"])
            groups = [(name, [item for item in rows if item["id"] in keep], 0) for name, rows in by_kind.items()]
            found[f"canvas/{row['id']}.canvas"] = grouped_canvas([g for g in groups if g[1]], snapshot["edge"])
    return found


def note_name(row):
    words = re.sub(r"[^\w ]+", " ", row["title"]).split()
    return f"{row['id']} {' '.join(words)[:60]}".strip()


def notes(snapshot):
    """One Markdown note per concept and idea, wiki-linked so Obsidian shows the same graph."""
    nodes = evaluation.index_nodes(snapshot)
    found = {}
    for row in snapshot["node"]:
        if row["kind"] not in NOTE_KINDS:
            continue
        lines = [f"# {row['id']} {row['title']}", "", f"Kind: {row['kind']}"]
        if row["kind"] in evaluation.SUBJECT_KINDS:
            stand = evaluation.standing(snapshot, nodes, row["id"])
            lines += [f"Status: {stand['status']}", f"Evidence confidence: {stand['confidence']}", "",
                      stand["scope"]]
        lines += ["", row["data"].get("summary", ""), "", "## Links"]
        for edge in snapshot["edge"]:
            if row["id"] in (edge["source"], edge["target"]):
                other = nodes[edge["target"] if edge["source"] == row["id"] else edge["source"]]
                direction = edge["relation"] if edge["source"] == row["id"] else f"{edge['relation']} (incoming)"
                label = f"[[{note_name(other)}]]" if other["kind"] in NOTE_KINDS else f"{other['id']} {other['title']}"
                lines.append(f"- {direction}: {label}")
        found[f"notes/{note_name(row)}.md"] = "\n".join(lines) + "\n"
    return found


def notebook_data(snapshot, rubric, generated, spec):
    """Everything the notebook shows. Page texts stay in the database and the JSON export."""
    nodes = evaluation.index_nodes(snapshot)
    rows = []
    for row in snapshot["node"]:
        item = {"id": row["id"], "kind": row["kind"], "title": row["title"], "data": row["data"]}
        if row["kind"] in evaluation.SUBJECT_KINDS:
            item["standing"] = evaluation.standing(snapshot, nodes, row["id"])
            item["scores"] = evaluation.scores(row["data"].get("ratings", []), rubric)
            item["card"] = opportunity.card(snapshot, row["id"], spec)
        rows.append(item)
    milestones = [event["data"] for event in snapshot["event"] if event["kind"] == "milestone"]
    return {"generated": generated, "metrics": evaluation.metrics(snapshot), "nodes": rows,
            "edges": [[edge["source"], edge["relation"], edge["target"]] for edge in snapshot["edge"]],
            "tasks": [{key: task[key] for key in ("id", "kind", "target", "state", "gain", "reason")}
                      for task in snapshot["task"]],
            "milestones": milestones}


def data_script(data):
    """A script file the notebook can load from disk. '<' is escaped so no page text can end the tag."""
    text = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return f"window.SCOUR = {text};\n"


def blind_sheet(snapshot, rng):
    """Ideas without ancestry, origin, scores or order, for a critic or a person who must not know."""
    ideas = [row for row in snapshot["node"] if row["kind"] in evaluation.SUBJECT_KINDS]
    rng.shuffle(ideas)
    lines = ["# Blind review", "", "Rate each item on its own. You are not told how it was produced.", ""]
    key = {}
    for number, row in enumerate(ideas, 1):
        lines += [f"## Item {number}", row["title"], "", row["data"].get("summary", ""), ""]
        key[f"Item {number}"] = row["id"]
    return "\n".join(lines), key

# ===== 3. RUN: what executes when this file is used =====
# (none: imported by the entrances)
