# FILE: evolve.py
# WHAT: Optional Scour Evolution: bank conceptual components, generate recipes, grow generations of ideas.
# ROLE: entrances
# TALKS TO: store.py, evolution.py, evaluation.py, evidence.py, workspace.py
# EDIT HERE: how much evidence raises an idea's quality in parent selection.

# ===== 1. SETUP: imports, settings, connections, tools =====
import argparse
import random
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / "rules"), str(SCRIPTS / "connections")]
import evaluation  # noqa: E402
import evidence  # noqa: E402
import evolution  # noqa: E402
import store  # noqa: E402
import workspace  # noqa: E402

EVIDENCE_WORTH = {"none": 0.0, "thin": 0.5, "moderate": 1.0, "strong": 1.5}

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def add_component(args):
    """A reusable part of an idea, kept with where it came from."""
    database = store.open_run(args.run)
    missing = [origin for origin in args.origin or [] if not store.node(database, origin)]
    if missing:
        raise SystemExit(f"No node {', '.join(missing)}")
    data = {"slot": args.slot, "domain": args.domain.lower()}
    ident, created = store.add_node(database, "component", args.text, data,
                                    store.current_task(database, args.worker),
                                    key=evidence.text_key(f"{args.slot} {args.text}"))
    for origin in args.origin or []:
        store.add_edge(database, ident, "discovered-from", origin)
    note = "" if args.origin else "  (no --origin: recorded as the model's own invention)"
    print(f"{ident} {'banked' if created else 'already banked'} as {args.slot}{note}")


def component_pool(database):
    pool = {}
    for age, row in enumerate(store.nodes(database, "component")):
        pool.setdefault(row["data"]["slot"], []).append(
            {"id": row["id"], "slot": row["data"]["slot"], "domain": row["data"]["domain"], "age": age,
             "title": row["title"]})
    return pool


def population(database, pool):
    """Ideas that have genes, with a quality that mixes ratings and evidence, and their novelty."""
    snapshot = store.snapshot(database)
    nodes = evaluation.index_nodes(snapshot)
    rubric = workspace.rubric_for(database)
    domains = {part["id"]: part["domain"] for parts in pool.values() for part in parts}
    ideas, earlier = [], []
    for row in snapshot["node"]:
        genes = row["data"].get("genes")
        if row["kind"] != "idea" or not genes:
            continue
        marks = evaluation.scores(row["data"].get("ratings", []), rubric)
        rated = [value for value in (marks["creativity"], marks["opportunity"]) if value is not None]
        level = evaluation.standing(snapshot, nodes, row["id"])["confidence"]
        ideas.append({"id": row["id"], "genes": genes, "state": row["data"].get("state"),
                      # an unrated idea sits in the middle, so it is neither buried nor favoured
                      "quality": (sum(rated) / len(rated) / 10 if rated else 0.5) + EVIDENCE_WORTH[level] / 3,
                      "novelty": evolution.novelty(genes, earlier),
                      "behaviour": {slot: domains.get(genes.get(slot), "?") for slot in ("mechanism", "audience")}})
        earlier.append(genes)
    return ideas


def generate(args):
    database = store.open_run(args.run)
    pool = component_pool(database)
    missing = [slot for slot in evolution.CORE_SLOTS if len(pool.get(slot, [])) < 2]
    if missing:
        raise SystemExit(f"Bank at least 2 components for: {', '.join(missing)} (evolve.py component ...)")
    number = store.setting(database, "evolve_round", 0) + 1
    store.set_setting(database, "evolve_round", number)
    rng = random.Random(f"{store.setting(database, 'seed', 0)}-{args.seed}-{number}")
    ideas = population(database, pool)
    parents = evolution.select_parents(ideas, rng)
    earlier = [row["data"] for row in store.nodes(database, "recipe")]
    used = {pair for recipe in earlier for pair in evolution.pairs_of(recipe["genes"])}
    made = evolution.recipes(pool, parents, used, args.count, rng, earlier)
    for recipe in made:
        print_recipe(database, pool, recipe, number)
    if len(made) < args.count:
        print(f"Only {len(made)} unused recipes can be made from this bank. Add components from new research.")
    print(f"\nFor each: evolve.py offspring {args.run} R# --title ... --summary ...   or   evolve.py discard ...")


# SPLIT: keeps its caller under the line cap
def print_recipe(database, pool, recipe, round_number):
    titles = {part["id"]: part["title"] for parts in pool.values() for part in parts}
    data = {**recipe, "round": round_number, "state": "open"}
    text = " + ".join(f"{slot}: {titles[part]}" for slot, part in recipe["genes"].items())
    ident = store.add_node(database, "recipe", text, data, store.current_task(database, "main"),
                           key=evidence.text_key(repr(evolution.recipe_key(recipe)) + text))[0]
    acting = f" (slot: {recipe['slot']})" if recipe.get("slot") else ""
    print(f"\n{ident} [{recipe['operator']}{acting}] parents: {', '.join(recipe['parents']) or 'none'}")
    print(f"  {evolution.OPERATORS[recipe['operator']]}")
    for slot, part in recipe["genes"].items():
        print(f"  {slot:13} {part}  {titles[part]}")


def offspring(args):
    database = store.open_run(args.run)
    recipe = store.node(database, args.recipe)
    if not recipe or recipe["kind"] != "recipe":
        raise SystemExit(f"No recipe {args.recipe}")
    parents = recipe["data"]["parents"]
    generation = 1 + max([store.node(database, parent)["data"].get("generation", 0) for parent in parents],
                         default=0)
    data = {"summary": args.summary, "state": "speculative", "genes": recipe["data"]["genes"],
            "operator": recipe["data"]["operator"], "recipe": args.recipe, "generation": generation}
    ident, created = store.add_node(database, "idea", args.title, data, store.current_task(database, args.worker))
    if not created:
        raise SystemExit(f"{ident} already has that title. Merge or rename, do not count it twice.")
    for parent in parents:
        store.add_edge(database, ident, "derived-from", parent)
    for part in recipe["data"]["genes"].values():
        store.add_edge(database, ident, "combines-with", part)
    for kind, target, weight in evaluation.followups(ident, args.title):
        store.add_task(database, kind, target, ident, kind, weight)
    store.change_node(database, args.recipe, state="used", idea=ident)
    print(f"{ident} generation {generation}; research tasks queued for originality, demand and weaknesses")


def discard(args):
    database = store.open_run(args.run)
    store.change_node(database, args.recipe, state="discarded", reason=args.reason)
    print(f"{args.recipe} discarded: {args.reason}")


def archive(args):
    database = store.open_run(args.run)
    ideas = population(database, component_pool(database))
    print("Niche elites (mechanism domain / audience domain):")
    for (mechanism, audience), idea in sorted(evolution.archive_elites(ideas).items()):
        print(f"  {mechanism} / {audience}: {idea['id']} quality {idea['quality']:.2f} novelty {idea['novelty']:.2f}")
    front = evolution.pareto_front(ideas, ["quality", "novelty"])
    print("Unbeaten on quality and novelty together: " + ", ".join(idea["id"] for idea in front))


def parser():
    top = argparse.ArgumentParser(description="Scour Evolution (optional).")
    commands = top.add_subparsers(dest="command", required=True)
    for name, action in [("component", add_component), ("generate", generate), ("offspring", offspring),
                         ("discard", discard), ("archive", archive)]:
        sub = commands.add_parser(name)
        sub.set_defaults(action=action)
        sub.add_argument("run")
        sub.add_argument("--worker", default="main")
        if name == "component":
            sub.add_argument("slot", choices=evolution.SLOTS)
            sub.add_argument("text")
            sub.add_argument("--domain", required=True, help="field it comes from, such as games or farming")
            sub.add_argument("--origin", action="append", help="finding or source id it was extracted from")
        if name == "generate":
            sub.add_argument("--count", type=int, default=12)
            sub.add_argument("--seed", type=int, default=0)
        if name in ("offspring", "discard"):
            sub.add_argument("recipe")
        if name == "offspring":
            sub.add_argument("--title", required=True)
            sub.add_argument("--summary", required=True)
        if name == "discard":
            sub.add_argument("--reason", required=True)
    return top

# ===== 3. RUN: what executes when this file is used =====
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    arguments = parser().parse_args()
    arguments.action(arguments)
