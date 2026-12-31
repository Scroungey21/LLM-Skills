# FILE: evolution.py
# WHAT: Combines conceptual components into recipes and keeps a diverse population of the results.
# ROLE: rules
# TALKS TO: nothing
# EDIT HERE: SLOTS (the parts an idea is made of) and OPERATORS (the ways to change one).

# ===== 1. SETUP: imports, settings, connections, tools =====
SLOTS = ["problem", "audience", "mechanism", "technology", "format", "distribution",
         "monetization", "emotion", "constraint"]
# A recipe needs at least these, or it is just a topic.
CORE_SLOTS = ["problem", "audience", "mechanism"]
# Operators that change which parts are used; the others only change what the model does with them.
GENE_OPERATORS = ["crossover", "distant-swap", "eliminate", "constraint", "inject"]
MEANING_OPERATORS = ["invert", "subdivide", "generalize"]
# Operators the script performs on genes, and the instruction the model then follows.
OPERATORS = {
    "pair-coverage": "Build an idea from these parts. They were picked because they were never combined.",
    "crossover": "Merge the two parents' parts into one coherent idea where each part needs the others.",
    "distant-swap": "One part was replaced by one from a far domain. Make the transfer work by mechanism.",
    "eliminate": "One part was removed. Design the idea so it no longer needs it.",
    "invert": "Reverse who does, pays, initiates or receives in the named slot, then rebuild.",
    "constraint": "The constraint part is now mandatory and extreme. Rebuild around it.",
    "inject": "A newly researched part was forced in. Use it as the load-bearing element.",
    "subdivide": "Split the named part into three narrower versions and take the least obvious one.",
    "generalize": "Raise the named part to its general mechanism, then re-specialize elsewhere.",
}

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def pairs_of(genes):
    """All unordered component pairs in a recipe."""
    parts = sorted(genes.values())
    return {(left, right) for index, left in enumerate(parts) for right in parts[index + 1:]}


# SPLIT: keeps its caller under the line cap
def covering_genes(pool, used_pairs, rng, attempts=24, size=4):
    """Greedy sample that uses as many never-combined pairs as possible. pool: slot -> [component]."""
    filled = [slot for slot in SLOTS if pool.get(slot)]
    best, best_score = {}, -1.0
    for _ in range(attempts):
        chosen = [slot for slot in CORE_SLOTS if slot in filled]
        others = [slot for slot in filled if slot not in chosen]
        rng.shuffle(others)
        chosen += others[:max(size - len(chosen), 0)]
        genes = {slot: rng.choice(pool[slot])["id"] for slot in chosen}
        fresh = len(pairs_of(genes) - used_pairs) + rng.random()
        if fresh > best_score:
            best, best_score = genes, fresh
    return best


# SPLIT: keeps its caller under the line cap
def mutate(genes, pool, domains, newest, operator, rng):
    """Apply one operator. Returns (new genes, slot it acted on)."""
    child = dict(genes)
    slot = rng.choice(sorted(child))
    if operator == "distant-swap":
        far = [part for part in pool[slot] if part["domain"] != domains.get(child[slot])]
        child[slot] = rng.choice(far or pool[slot])["id"]
    elif operator == "eliminate" and len(child) > 2:
        removable = sorted(set(child) - set(CORE_SLOTS)) or sorted(child)
        slot = rng.choice(removable)
        del child[slot]
    elif operator == "inject" and newest:
        part = rng.choice(newest)
        slot = part["slot"]
        child[slot] = part["id"]
    elif operator == "constraint" and pool.get("constraint"):
        slot = "constraint"
        child[slot] = rng.choice(pool[slot])["id"]
    return child, slot


# SPLIT: one breeding operator
def crossover(left, right, rng):
    """Uniform crossover over the union of both parents' slots."""
    child = {}
    for slot in SLOTS:
        options = [parent[slot] for parent in (left, right) if slot in parent]
        if options:
            child[slot] = rng.choice(options)
    return child


def recipe_key(recipe):
    """Same parts count as the same recipe, unless the model is asked to do something new with them."""
    meaning = recipe["operator"] in MEANING_OPERATORS
    return (frozenset(recipe["genes"].values()), recipe["operator"] if meaning else "",
            recipe.get("slot") if meaning else None)


def recipes(pool, parents, used_pairs, count, rng, seen=(), operators=GENE_OPERATORS + MEANING_OPERATORS):
    """Next generation: a third fresh combinations, the rest bred from parents.

    pool: slot -> [{id, slot, domain, age}]; parents: [{id, genes}] chosen by select_parents.
    seen: recipes already proposed, so none is ever handed out twice.
    """
    domains = {part["id"]: part["domain"] for parts in pool.values() for part in parts}
    newest = sorted((part for parts in pool.values() for part in parts),
                    key=lambda part: -part["age"])[:5]
    used = set(used_pairs)
    known = {recipe_key(old) for old in seen}
    made = []
    for index in range(count * 6):
        if len(made) == count:
            break
        operator = "pair-coverage"
        lineage = []
        if parents and len(made) % 3 and index < count * 4:
            operator = operators[rng.randrange(len(operators))]
            first = parents[rng.randrange(len(parents))]
            genes, lineage, slot = dict(first["genes"]), [first["id"]], None
            if operator == "crossover" and len(parents) > 1:
                second = rng.choice([parent for parent in parents if parent["id"] != first["id"]])
                genes, lineage = crossover(genes, second["genes"], rng), [first["id"], second["id"]]
            else:
                genes, slot = mutate(genes, pool, domains, newest, operator, rng)
        else:
            genes, slot = covering_genes(pool, used, rng), None
        recipe = {"operator": operator, "genes": genes, "parents": lineage, "slot": slot}
        if genes and recipe_key(recipe) not in known:
            known.add(recipe_key(recipe))
            used |= pairs_of(genes)
            made.append(recipe)
    return made


# SPLIT: the niche definition, the one place to change it
def cell_of(idea):
    """MAP-Elites niche: which kind of mechanism, aimed at which audience."""
    return (idea["behaviour"].get("mechanism", "?"), idea["behaviour"].get("audience", "?"))


def archive_elites(ideas):
    """Best idea per niche. An original idea with weak scores still holds its niche."""
    elites = {}
    for idea in ideas:
        cell = cell_of(idea)
        if cell not in elites or idea["quality"] > elites[cell]["quality"]:
            elites[cell] = idea
    return elites


# SPLIT: the Pareto test by name
def dominates(left, right, axes):
    return all(left[axis] >= right[axis] for axis in axes) and any(left[axis] > right[axis]
                                                                for axis in axes)


def pareto_front(ideas, axes):
    """Ideas that no other idea beats on every axis at once."""
    return [idea for idea in ideas if not any(dominates(other, idea, axes) for other in ideas)]


def novelty(genes, others, neighbours=5):
    """Mean gene distance (1 - Jaccard) to the nearest previous recipes. 1.0 means nothing like it."""
    mine = set(genes.values())
    distances = sorted(1.0 - len(mine & set(other.values())) / len(mine | set(other.values()))
                       for other in others)
    nearest = distances[:neighbours]
    return sum(nearest) / len(nearest) if nearest else 1.0


def select_parents(ideas, rng, count=12):
    """Half from the quality-novelty front, half the best of each niche (experiment 5).

    Rejected and speculative ideas stay eligible: being unusual is enough to reach the front.
    """
    if not ideas:
        return []
    front = pareto_front(ideas, ["quality", "novelty"])
    rng.shuffle(front)
    elites = sorted(archive_elites(ideas).values(), key=lambda idea: -idea["quality"])
    picked = {idea["id"]: idea for idea in front[:count // 2] + elites[:count // 2]}
    return list(picked.values())


# ===== 3. RUN: what executes when this file is used =====
# (none: this file only decides; connections and entrances act)
