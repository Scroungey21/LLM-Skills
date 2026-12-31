# FILE: opportunity.py
# WHAT: Measures an idea: proven and inferred demand, competition ratio, uniqueness and the target line.
# ROLE: rules
# TALKS TO: tuning.py, evidence.py, audience.py
# EDIT HERE: OPENED and the demand levels; limits live in assets/measures.json.
# WHY LONG: one idea's scorecard is one thing; splitting it would spread its definitions.

# ===== 1. SETUP: imports, settings, connections, tools =====
import json
import re

import audience
import evidence
import tuning

SUBJECT_KINDS = ["idea", "opportunity", "hypothesis"]
# A request seen only in a search snippet is a lead to open, not proof.
OPENED = ("raw", "transcript", "summary")
NOT_PEOPLE = ("seller", "bot")

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def marked(snapshot, subject, mark):
    return [row for row in snapshot["node"] if row["kind"] == "finding" and row["data"].get("about") == subject
            and mark in row["data"]]


# SPLIT: keeps facts_for under the line cap
def demand(nodes, signals):
    """Proven demand: distinct people who were seen asking for this, or for a close variant."""
    people = {"exact": set(), "variant": set(), "paying": set(), "unopened": set()}
    excluded = 0
    for row in signals:
        source, mark = nodes[row["data"]["source"]]["data"], row["data"]["demand"]
        who = (source["publisher"], mark.get("who") or source.get("author") or source["url"])
        if mark["account"] in NOT_PEOPLE:
            excluded += 1
        elif source["fidelity"] not in OPENED:
            people["unopened"].add(who)
        else:
            people[mark["match"]].add(who)
            if mark["type"] == "paying":
                people["paying"].add(who)
    askers = people["exact"] | people["variant"]
    level = ("proven" if people["exact"] else "proven for a variant only" if people["variant"] else "not proven")
    return {"level": level, "askers": len(askers), "exact": len(people["exact"]),
            "variant": len(people["variant"] - people["exact"]), "platforms": len({who[0] for who in askers}),
            "exact_platforms": len({who[0] for who in people["exact"]}), "paying": len(people["paying"]),
            "unopened": len(people["unopened"] - askers), "from sellers or bots": excluded}


# SPLIT: inferred demand is its own rule, never mixed with proof
def potential(nodes, needs):
    """Inferred demand: what an industry's own work justifies, even if nobody asked. Never counted as proof."""
    publishers = {nodes[row["data"]["source"]]["data"]["publisher"] for row in needs}
    level = "justified" if len(needs) >= 2 and len(publishers) >= 2 else "plausible" if needs else "not shown"
    return {"level": level, "needs": len(needs), "publishers": len(publishers),
            "chains": [f"{row['data']['need']['industry']}: {row['data']['need']['because']}" for row in needs]}


def searches(snapshot, subject, kinds, prefix=""):
    found = []
    for task in snapshot["task"]:
        if task["subject"] == subject and task["kind"] in kinds and task["target"].startswith(prefix):
            found += json.loads(task["searched"]) if task["searched"] else []
    return sorted(set(found))


# SPLIT: the one definition of an adequate competitor search
def searched_enough(queries):
    platforms = {query.split(":")[0] for query in queries}
    return len(queries) >= evidence.SEARCHES_REQUIRED and len(platforms) >= evidence.PLATFORMS_REQUIRED


# SPLIT: keeps facts_for under the line cap
def competition(snapshot, nodes, subject, askers, weights):
    """Competition ratio: weighted competitors found, per distinct person asking."""
    rivals = []
    for edge in snapshot["edge"]:
        if edge["relation"] != "competes-with" or subject not in (edge["source"], edge["target"]):
            continue
        other = edge["source"] if edge["target"] == subject else edge["target"]
        match = edge["note"] if edge["note"] in weights else "direct active"
        rivals.append({"id": other, "name": nodes[other]["title"], "match": match})
    weighted = round(sum(weights[rival["match"]] for rival in rivals), 2)
    queries = searches(snapshot, subject, ("prior-art", "disprove"))
    complete = searched_enough(queries)
    direct = any(rival["match"] == "direct active" for rival in rivals)
    unique = ("already exists" if direct else "close alternatives exist" if rivals else
              f"none found in {len(queries)} searches" if complete else "not searched enough")
    return {"ratio": round(weighted / askers, 3) if askers and (rivals or complete) else None,
            "weighted": weighted, "rivals": rivals, "searches": len(queries), "complete": complete,
            "uniqueness": unique}


# SPLIT: which recorded value counts is one rule of its own
def recorded(data, metric, criterion):
    """The value that counts: sourced beats estimate, each rater's latest, then the least favourable."""
    mine = [item for item in data.get("measures", []) if item["metric"] == metric]
    sourced = [item for item in mine if item["basis"] == "sourced"]
    chosen = sourced if sourced or criterion.get("sourced_only") else mine
    latest = {item["by"]: item["value"] for item in chosen}
    if not latest:
        return None, None
    worst = max(latest.values()) if "max" in criterion else min(latest.values())
    return worst, "measured" if sourced else "estimate"


# SPLIT: the pass test in one place
def meets(value, criterion):
    return value <= criterion["max"] if "max" in criterion else value >= criterion["min"]


# SPLIT: keeps judge under the line cap
def judge_marketing(criterion, facts):
    free = [row for row in facts["channels"] if row["data"]["channel"]["cost"] == "free"]
    if free:
        return "pass", f"{len(free)} free channel(s)", "measured"
    spend, basis = recorded(facts["data"], "marketing cost", criterion)
    if spend is not None and facts["channels"]:
        return ("pass" if spend <= criterion["max"] else "fail"), f"{spend:g} a month", basis
    if facts["channels"] and criterion["max"] == 0:
        return "fail", "only paid channels found", "measured"
    return "unmeasured", "no channel recorded", None


# SPLIT: keeps card under the line cap
def judge(criterion, facts):
    """(state, what was seen, basis) for one criterion."""
    found, rivals = facts["demand"], facts["competition"]
    if criterion["kind"] == "audience":
        deep = audience.understood(facts["audiences"], criterion["min"], facts["must_have"])
        shown = ", ".join(f"{item['name']}: {len(item['sourced'])} sourced layers" for item in facts["audiences"])
        return ("pass" if deep else "unmeasured"), shown or "no audience linked", "measured" if deep else None
    if criterion["kind"] == "demand":
        enough = found["exact"] >= criterion["min"] and found["exact_platforms"] >= criterion["platforms"]
        shown = f"{found['exact']} asking on {found['exact_platforms']} platform(s), {found['variant']} for variants"
        state = "pass" if enough else "fail" if facts["demand_searched"] else "unmeasured"
        return state, shown, "measured" if found["askers"] else None
    if criterion["kind"] == "paying":
        state = "pass" if found["paying"] >= criterion["min"] else "fail" if facts["demand_searched"] else "unmeasured"
        return state, f"{found['paying']} paying or offering to", "measured" if found["paying"] else None
    if criterion["kind"] == "competition":
        if rivals["ratio"] is None:
            return "unmeasured", "needs both a competitor search and people asking", None
        over = rivals["ratio"] > criterion["max"]
        state = "fail" if over else "pass" if rivals["complete"] else "unmeasured"
        return state, f"ratio {rivals['ratio']:g} ({rivals['weighted']:g} weighted competitors)", "measured"
    if criterion["kind"] == "marketing":
        return judge_marketing(criterion, facts)
    value, basis = recorded(facts["data"], criterion.get("record_as", criterion["name"]), criterion)
    if value is None:
        return "unmeasured", "nothing recorded", None
    return ("pass" if meets(value, criterion) else "fail"), f"{value:g}", basis


# SPLIT: keeps card under the line cap
def facts_for(snapshot, nodes, subject, spec):
    found = demand(nodes, marked(snapshot, subject, "demand"))
    platforms = {query.split(":")[0] for query in searches(snapshot, subject, ("measure",), "demand of ")}
    return {"data": nodes[subject]["data"], "demand": found, "channels": marked(snapshot, subject, "channel"),
            "potential": potential(nodes, marked(snapshot, subject, "need")),
            "competition": competition(snapshot, nodes, subject, found["askers"], spec["competitor_weights"]),
            "audiences": audience.served(snapshot, subject), "must_have": spec["audiences"]["must_have"],
            "precedents": len(marked(snapshot, subject, "precedent")),
            "demand_searched": len(platforms) >= evidence.PLATFORMS_REQUIRED}


# SPLIT: keeps card under the line cap
def line_for(snapshot, spec):
    custom = [row for row in snapshot["node"] if row["kind"] == "metric"]
    return tuning.criteria(spec, snapshot["setting"], custom)


def card(snapshot, subject, spec):
    """Everything measured about one idea, and how far it is from the target line."""
    nodes = {row["id"]: row for row in snapshot["node"]}
    facts = facts_for(snapshot, nodes, subject, spec)
    category = nodes[subject]["data"].get("category", "")
    results = []
    if not category:
        results.append({"name": "category", "state": "unmeasured", "shown": "not set", "basis": None,
                        "how": "set it with measure.py category"})
    for criterion in line_for(snapshot, spec):
        if criterion.get("media_only") and category not in spec["media"]:
            continue
        state, shown, basis = judge(criterion, facts)
        results.append({"name": criterion["name"], "state": state, "shown": shown, "basis": basis,
                        "limit": criterion.get("max", criterion.get("min")), "yours": criterion.get("yours", False),
                        "how": criterion["how"]})
    count = {state: sum(1 for item in results if item["state"] == state) for state in ("pass", "fail", "unmeasured")}
    verdict = ("rejected" if nodes[subject]["data"].get("state") == "rejected" else
               "below the line" if count["fail"] else "unproven" if count["unmeasured"] else "meets the line")
    return {"id": subject, "title": nodes[subject]["title"], "category": category or "uncategorised",
            "verdict": verdict, **count, "estimates": sum(1 for item in results if item["basis"] == "estimate"),
            "demand": facts["demand"], "potential": facts["potential"], "competition": facts["competition"],
            "audiences": facts["audiences"], "precedents": facts["precedents"], "criteria": results}


def rank(snapshot, spec):
    """Ideas closest to the line first. Rejected ones sink to the bottom but stay listed."""
    cards = [card(snapshot, row["id"], spec) for row in snapshot["node"] if row["kind"] in SUBJECT_KINDS]
    return sorted(cards, key=lambda item: (item["verdict"] == "rejected", item["fail"], -item["pass"],
                                           -item["demand"]["askers"], item["id"]))


def table(cards):
    lines = ["| idea | kind | verdict | pass / fail / unmeasured | asking (platforms) | potential | ratio | "
             "uniqueness |", "|---|---|---|---|---|---|---|---|"]
    for item in cards:
        ratio = item["competition"]["ratio"]
        title = f"{item['id']} {item['title']}".replace("|", "/")
        lines.append(f"| {title} | {item['category']} | {item['verdict']} | {item['pass']} / {item['fail']} / "
                     f"{item['unmeasured']} | {item['demand']['askers']} ({item['demand']['platforms']}) | "
                     f"{item['potential']['level']} | {'?' if ratio is None else ratio} | "
                     f"{item['competition']['uniqueness']} |")
    return "\n".join(lines) + "\n"


# SPLIT: the list of what is still missing, separate from how a task is worded
def missing(item):
    """(label, task kind, what to do) for everything that could still be settled on a card."""
    found = []
    failed = [result["name"] for result in item["criteria"] if result["state"] == "fail"]
    for result in item["criteria"]:
        name, state = result["name"], result["state"]
        label = {"demand proven": "demand", "value": "demand", "audience understood": "audience"}.get(name, name)
        if label == "audience" and item["audiences"]:
            continue  # the layers have their own tasks, one per audience
        settled = state == "pass" or (state == "fail" and label != "demand")
        cheap_estimate = result["basis"] is None and set(failed) - {"demand proven", "value"}
        if settled or (cheap_estimate and label not in ("demand", "category", "competition")):
            continue
        kind = "prior-art" if name == "competition" else "measure"
        if label not in [entry[0] for entry in found]:
            found.append((label, kind, result["how"]))
    if item["potential"]["level"] != "justified":
        found.append(("need", "measure", "which industry's ordinary work requires this, with a source for each "
                      "fact; record with measure.py need"))
    if not item["precedents"]:
        found.append(("precedent", "measure", "what has worked here before and what about people made it work; "
                      "record the mechanism with measure.py precedent, then bank it for breeding"))
    if len(item["audiences"]) == 1:
        found.append(("second audience", "measure", "a very different audience with the same underlying need"))
    return found


def attempts(snapshot, subject, label):
    return sum(1 for task in snapshot["task"] if task["subject"] == subject and task["finished"]
               and task["target"].startswith(f"{label} of {subject}:"))


def measuring_tasks(snapshot, spec):
    """One open measurement per idea, the least tried first. A repeat must find another way to measure."""
    busy = {task["subject"] for task in snapshot["task"] if task["state"] in ("pending", "investigating")
            and re.match(rf"[^:]+ of {task['subject']}:", task["target"])}
    tasks = []
    for row in snapshot["node"]:
        if row["kind"] not in SUBJECT_KINDS or row["id"] in busy or row["data"].get("state") == "rejected":
            continue
        wanted = missing(card(snapshot, row["id"], spec))
        if not wanted:
            continue
        label, kind, how = min(wanted, key=lambda entry: attempts(snapshot, row["id"], entry[0]))
        tried = attempts(snapshot, row["id"], label)
        again = f" (attempt {tried + 1}: the last way did not settle it, find a different one)" if tried else ""
        tasks.append((kind, f"{label} of {row['id']}: {how}{again}", max(0.8 - 0.15 * tried, 0.3), row["id"]))
    return tasks


def coverage_tasks(snapshot, spec):
    """Point a search at the allowed kind of thing with the fewest ideas, rotating until there are some."""
    allowed = tuning.categories(spec, snapshot["setting"])
    waiting = any(task["target"].startswith("category ") and task["state"] == "pending" for task in snapshot["task"])
    if len(allowed) < 2 or waiting:
        return []
    ideas = [row["data"].get("category") for row in snapshot["node"] if row["kind"] in SUBJECT_KINDS]
    tried = {name: sum(1 for task in snapshot["task"] if task["target"].startswith(f"category {name}:"))
             for name in allowed}
    thinnest = min(allowed, key=lambda name: (ideas.count(name), tried[name]))
    return [("search", f"category {thinnest}: opportunities of this kind, and who needs them, for: "
                       f"{snapshot['setting']['objective']} (attempt {tried[thinnest] + 1})", 0.5, "")]

# ===== 3. RUN: what executes when this file is used =====
# (none: imported by the entrances and exports.py)
