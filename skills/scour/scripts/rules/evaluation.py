# FILE: evaluation.py
# WHAT: Reads a snapshot of the research graph: standing of each idea, open gaps, and progress counts.
# ROLE: rules
# TALKS TO: evidence.py
# EDIT HERE: DISAGREEMENT and the follow-up tasks every new idea receives.

# ===== 1. SETUP: imports, settings, connections, tools =====
import itertools
import json

import evidence

# Raters this far apart on a 0-10 dimension are reported as disagreeing.
DISAGREEMENT = 3
SUBJECT_KINDS = ["idea", "opportunity", "hypothesis"]
# Every new idea is immediately researched from these angles.
FOLLOWUPS = [("prior-art", "Find existing versions of {id} '{title}': other names, other languages, open source, "
                           "discontinued, substitutes. Record platform:language:query for each search", 0.85),
             ("investigate", "Is there demand for {id} '{title}'? Search X, Reddit, forums, reviews and issues for people "
                             "asking, complaining, working around or paying; record each with measure.py signal", 0.75),
             ("disprove", "Try to kill {id} '{title}': feasibility, costs, platform rules, acquisition, "
                          "legal limits, people who tried it", 0.7)]

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def followups(ident, title):
    return [(kind, text.format(id=ident, title=title), weight) for kind, text, weight in FOLLOWUPS]


def index_nodes(snapshot):
    return {row["id"]: row for row in snapshot["node"]}


def linked_evidence(snapshot, nodes, subject, relation):
    """The findings tied to a subject, with the publisher and trust level of each."""
    found = []
    for edge in snapshot["edge"]:
        finding = nodes.get(edge["source"])
        if edge["target"] != subject or edge["relation"] != relation or not finding or finding["kind"] != "finding":
            continue
        source = nodes[finding["data"]["source"]]["data"]
        original = nodes.get(source.get("copy_of") or "", {}).get("data", source)
        found.append({"id": finding["id"], "publisher": original["publisher"], "kind": finding["data"]["kind"],
                      "level": evidence.source_level(source["type"], source["fidelity"])})
    return found


def searches_for(snapshot, subject, kind):
    """(searches recorded, done) across this subject's tasks of one kind."""
    mine = [task for task in snapshot["task"] if task["subject"] == subject and task["kind"] == kind]
    recorded = [entry for task in mine for entry in json_list(task["searched"])]
    return recorded, any(task["state"] == "investigated" for task in mine)


# SPLIT: tolerant reading of stored text
def json_list(text):
    return json.loads(text) if text else []


def standing(snapshot, nodes, subject):
    """Evidence confidence, challenge status and search scope. None of it is model opinion."""
    support = linked_evidence(snapshot, nodes, subject, "supports")
    against = linked_evidence(snapshot, nodes, subject, "contradicts")
    competitors = sum(1 for edge in snapshot["edge"]
                      if edge["relation"] == "competes-with" and subject in (edge["source"], edge["target"]))
    searches = searches_for(snapshot, subject, "prior-art")[0]
    disproved = searches_for(snapshot, subject, "disprove")[1]
    level = evidence.confidence(support, against)
    rejected = nodes[subject]["data"].get("state") == "rejected"
    return {"confidence": level, "supporting": len(support), "against": len(against), "competitors": competitors,
            "status": evidence.challenge_status(level, searches, disproved, competitors, rejected),
            "scope": evidence.scope_statement(searches, competitors)}


def scores(ratings, rubric):
    """Per axis: mean over dimensions of the mean over raters, each rater's latest word counting."""
    latest = {(rating["dimension"], rating["by"]): rating["value"] for rating in ratings}
    result = {"creativity": None, "opportunity": None, "disagreements": []}
    for axis in ("creativity", "opportunity"):
        means = []
        for dimension in rubric[axis]:
            values = [value for (name, _), value in latest.items() if name == dimension]
            if values:
                means.append(sum(values) / len(values))
                if max(values) - min(values) >= DISAGREEMENT:
                    result["disagreements"].append(dimension)
        result[axis] = round(sum(means) / len(means), 2) if means else None
    return result


def gaps(snapshot, pair_limit=4):
    """What the graph is missing. The lists feed frontier.gap_tasks."""
    nodes = index_nodes(snapshot)
    edges = snapshot["edge"]
    subjects = [row for row in snapshot["node"] if row["kind"] in SUBJECT_KINDS]
    live = [row["id"] for row in subjects if row["data"].get("state") != "rejected"]
    searched = {task["subject"] for task in snapshot["task"] if task["kind"] == "prior-art"}
    challenged = {task["subject"] for task in snapshot["task"] if task["kind"] == "disprove"}
    thin = [ident for ident in live if linked_evidence(snapshot, nodes, ident, "supports")
            and standing(snapshot, nodes, ident)["confidence"] == "thin"]
    return {"contradictions": conflicts(nodes, edges, live),
            "unchallenged": [ident for ident in live if ident not in challenged],
            "unsearched_ideas": [ident for ident in live if ident not in searched],
            "reconsider": reconsiderable(snapshot, subjects),
            "single_source": thin,
            "unlinked_pairs": unlinked_pairs(snapshot, nodes)[:pair_limit]}


# SPLIT: keeps its caller under the line cap
def conflicts(nodes, edges, live):
    """Claims that disagree: two findings directly, or findings for and against the same living idea."""
    found = [(edge["source"], edge["target"]) for edge in edges if edge["relation"] == "contradicts"
             and nodes[edge["source"]]["kind"] == nodes[edge["target"]]["kind"] == "finding"]
    for ident in live:
        sides = {relation: [edge["source"] for edge in edges if edge["target"] == ident
                            and edge["relation"] == relation and nodes[edge["source"]]["kind"] == "finding"]
                 for relation in ("supports", "contradicts")}
        if sides["supports"] and sides["contradicts"]:
            found.append((sides["supports"][0], sides["contradicts"][0]))
    return found


# SPLIT: keeps its caller under the line cap
def reconsiderable(snapshot, subjects):
    """Rejected ideas whose components gained new support after the rejection."""
    found = []
    for idea in subjects:
        since = idea["data"].get("rejected_at")
        parts = set(idea["data"].get("genes", {}).values())
        if since and any(edge["target"] in parts and edge["relation"] == "supports" and edge["created"] > since
                         for edge in snapshot["edge"]):
            found.append(f"{idea['id']} (rejected: {idea['data'].get('reason', '')})")
    return found


# SPLIT: keeps its caller under the line cap
def unlinked_pairs(snapshot, nodes):
    """Concepts that share a neighbour but have no relationship recorded between them."""
    neighbours = {}
    for edge in snapshot["edge"]:
        neighbours.setdefault(edge["source"], set()).add(edge["target"])
        neighbours.setdefault(edge["target"], set()).add(edge["source"])
    topics = sorted(ident for ident, row in nodes.items() if row["kind"] in ("concept", "entity"))
    pairs = []
    for left, right in itertools.combinations(topics[-200:], 2):
        shared = neighbours.get(left, set()) & neighbours.get(right, set())
        if shared and right not in neighbours.get(left, set()):
            pairs.append((len(shared), f"{left} '{nodes[left]['title']}'", f"{right} '{nodes[right]['title']}'"))
    return [(left, right) for _, left, right in sorted(pairs, reverse=True)]


# WHY LONG: a flat table, one line per reported measure
def metrics(snapshot):
    """Counts that keep discovered, retrieved, analysed, generated and checked apart."""
    nodes = index_nodes(snapshot)
    by_kind = {}
    for row in snapshot["node"]:
        by_kind.setdefault(row["kind"], []).append(row)
    sources = by_kind.get("source", [])
    analysed = {row["data"]["source"] for row in by_kind.get("finding", [])}
    states = {}
    for task in snapshot["task"]:
        states[task["state"]] = states.get(task["state"], 0) + 1
    standings = [standing(snapshot, nodes, row["id"]) for kind in SUBJECT_KINDS for row in by_kind.get(kind, [])]
    sightings = [task["sightings"] for task in snapshot["task"] if task["kind"] == "read"]
    return {
        "links discovered": len(sightings),
        "sources retrieved": len(sources),
        "sources analysed": len(analysed),
        "copies of other sources": sum(1 for row in sources if row["data"].get("copy_of")),
        "read in full or transcribed": sum(1 for row in sources if row["data"].get("fidelity") in ("raw", "transcript")),
        "publishers": len({row["data"].get("publisher") for row in sources}),
        "findings": len(by_kind.get("finding", [])),
        "entities": len(by_kind.get("entity", [])),
        "concepts": len(by_kind.get("concept", [])),
        "components": len(by_kind.get("component", [])),
        "relationships": len(snapshot["edge"]),
        "hypotheses and ideas generated": len(standings),
        "survived challenge": sum(1 for item in standings if item["status"].startswith("survived")),
        "rejected": sum(1 for item in standings if item["status"] == "rejected"),
        "insufficiently validated": sum(1 for item in standings if item["status"] == "insufficiently validated"),
        "generations": max([row["data"].get("generation", 0) for row in by_kind.get("idea", [])], default=0),
        "tasks investigated": states.get("investigated", 0),
        "tasks pending": states.get("pending", 0),
        "tasks inaccessible": states.get("inaccessible", 0),
        "unseen share of links": round(evidence.unseen_share_of(sightings), 2),
    }

# ===== 3. RUN: what executes when this file is used =====
# (none: imported by the entrances)
