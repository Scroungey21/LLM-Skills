# FILE: audience.py
# WHAT: How well an audience is understood, layer by layer, and which layer to research next.
# ROLE: rules
# TALKS TO: nothing
# EDIT HERE: layers and must-haves are in assets/audiences.json.

# ===== 1. SETUP: imports, settings, connections, tools =====
import re

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def layers_of(snapshot, audience):
    """layer -> "sourced" or "inferred". A sourced fact outranks a guess about the same layer."""
    found = {}
    for row in snapshot["node"]:
        data = row["data"]
        if data.get("about") != audience or "layer" not in data:
            continue
        kind = "sourced" if data.get("source") else "inferred"
        found[data["layer"]] = "sourced" if "sourced" in (kind, found.get(data["layer"])) else kind
    return found


def served(snapshot, idea):
    """The audiences an idea is linked to, with how deep each one has been studied."""
    titles = {row["id"]: row["title"] for row in snapshot["node"] if row["kind"] == "audience"}
    found = []
    for edge in snapshot["edge"]:
        if edge["source"] == idea and edge["target"] in titles:
            layers = layers_of(snapshot, edge["target"])
            sourced = [name for name, kind in layers.items() if kind == "sourced"]
            found.append({"id": edge["target"], "name": titles[edge["target"]], "sourced": sourced,
                          "inferred": [name for name in layers if name not in sourced]})
    return found


def understood(audiences, minimum, must_have):
    """True when one served audience is studied deeply enough, on sourced facts."""
    return any(len(item["sourced"]) >= minimum and set(must_have) <= set(item["sourced"]) for item in audiences)


def layer_tasks(snapshot, spec):
    """One open layer per audience: the least tried of those without a sourced fact."""
    busy = {task["subject"] for task in snapshot["task"] if task["state"] in ("pending", "investigating")
            and re.match(rf"[^:]+ of {task['subject']}:", task["target"])}
    tasks = []
    for row in snapshot["node"]:
        if row["kind"] != "audience" or row["id"] in busy:
            continue
        known = layers_of(snapshot, row["id"])
        open_layers = [layer for layer in spec["layers"] if known.get(layer["name"]) != "sourced"]
        if not open_layers:
            continue
        tried = {layer["name"]: sum(1 for task in snapshot["task"] if task["finished"]
                                    and task["target"].startswith(f"{layer['name']} of {row['id']}:"))
                 for layer in open_layers}
        layer = min(open_layers, key=lambda item: tried[item["name"]])
        again = " (find a different way than before)" if tried[layer["name"]] else ""
        target = f"{layer['name']} of {row['id']}: {layer['how']}{again}"
        tasks.append(("measure", target, max(0.7 - 0.15 * tried[layer["name"]], 0.3), row["id"]))
    return tasks

# ===== 3. RUN: what executes when this file is used =====
# (none: imported by opportunity.py and the entrances)
