# FILE: run_benchmarks.py
# WHAT: Runs the controlled experiments on Scour's mechanisms and writes results as JSON and Markdown.
# ROLE: benchmarks
# TALKS TO: synthetic_world.py, ../scripts/rules/frontier.py, ../scripts/rules/evolution.py, ../scripts/rules/evidence.py
# EDIT HERE: SEEDS, BUDGETS and the strategy tables.
# WHY LONG: five experiments share one report writer.

# ===== 1. SETUP: imports, settings, connections, tools =====
import json
import random
import statistics
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts" / "rules"))
import evidence  # noqa: E402
import evolution  # noqa: E402
import frontier  # noqa: E402
import synthetic_world as world  # noqa: E402

SEEDS = 30
# Choices were tuned on seeds 0-29; FIRST_SEED=100 reports on seeds they never saw.
FIRST_SEED = 100
BUDGETS = [100, 300, 600]
TRAVERSALS = {"breadth-first": ["oldest"], "depth-first": ["newest"], "best-first": ["relevance"],
              "novelty": ["novelty"], "uncertainty": ["uncertainty"], "random": ["random"],
              "hybrid-even": ["relevance", "novelty", "uncertainty", "oldest", "random"],
              "best-first, no site memory": ["relevance"],
              "shipped blend": frontier.SELECTOR_MIX}

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def crawl(pages, index, mix, budget, seed, mine_terms=True, expand=True, weight=frontier.TRACK_WEIGHT):
    """A scripted researcher. Returns a snapshot of what it had found at each budget point."""
    rng = random.Random(seed)
    pending, queued, searched, record = [], set(), set(), {}
    clues, hosts, reads, turn, snapshots = {}, set(), 0, 0, {}

    def enqueue(number, depth, uncertainty):
        if number not in queued:
            queued.add(number)
            pending.append({"page": number, "depth": depth, "cluster": pages[number]["host"],
                            "relevance": world.anchor_relevance(pages[number], rng),
                            "uncertainty": uncertainty})

    def search(term, depth):
        searched.add(term)
        for number in index.get(term, [])[:8]:
            enqueue(number, depth, 0)

    search("t0", 0)
    while reads < budget:
        if not pending:
            left = sorted(set(index) - searched)
            if not expand or not left:
                break
            search(rng.choice(left), 0)
            continue
        task = frontier.choose_next(pending, turn, record, rng, mix, weight)
        pending.remove(task)
        turn += 1
        reads += 1
        page = pages[task["page"]]
        read_count, useful = record.get(page["host"], (0, 0))
        record[page["host"]] = (read_count + 1, useful + bool(page["clues"] and not page["blocked"]))
        if not page["blocked"]:
            hosts.add(page["host"])
            for clue in page["clues"]:
                clues[clue] = clues.get(clue, 0) + 1
            single = sum(1 for clue in page["clues"] if clues[clue] == 1)
            for target in page["links"]:
                enqueue(target, task["depth"] + 1, single)
            if mine_terms:
                for term in sorted(page["terms"] - searched):
                    search(term, task["depth"] + 1)
        if reads in BUDGETS:
            snapshots[reads] = measure(clues, hosts)
    for point in BUDGETS:
        snapshots.setdefault(point, measure(clues, hosts))
    return snapshots


def measure(clues, hosts):
    gems = sum(1 for gem in range(world.GEMS) if all((gem, part) in clues for part in range(3)))
    return {"gems": gems, "clues": len(clues), "hosts": len(hosts),
            "confirmed": sum(1 for count in clues.values() if count > 1)}


def scripted_fixed_plans(pages, index, budget, seed, queries, depth_limit):
    """Plan first, then read what the plan found. It stops when the plan is used up."""
    rng = random.Random(seed)
    pending = [(number, 0) for term in queries for number in index.get(term, [])[:10]]
    seen, clues, hosts, reads = set(), {}, set(), 0
    while pending and reads < budget:
        number, depth = pending.pop(0)
        if number in seen:
            continue
        seen.add(number)
        reads += 1
        page = pages[number]
        if page["blocked"]:
            continue
        hosts.add(page["host"])
        for clue in page["clues"]:
            clues[clue] = clues.get(clue, 0) + 1
        if depth < depth_limit:
            pending += [(target, depth + 1) for target in page["links"]
                        if world.anchor_relevance(pages[target], rng) > 0.5]
    return measure(clues, hosts), reads


def seeds():
    return range(FIRST_SEED, FIRST_SEED + SEEDS)


def summarise(values):
    return f"{statistics.mean(values):.1f} ± {statistics.pstdev(values):.1f}"


def traversal_experiment():
    table = {}
    for environment in world.ENVIRONMENTS:
        worlds = {seed: world.build_world(environment, seed) for seed in seeds()}
        indexes = {seed: world.search_index(pages) for seed, pages in worlds.items()}
        for name, mix in TRAVERSALS.items():
            weight = 0.0 if "no site memory" in name else frontier.TRACK_WEIGHT
            runs = [crawl(worlds[seed], indexes[seed], mix, max(BUDGETS), seed, weight=weight)
                    for seed in seeds()]
            table[f"{environment}|{name}"] = {
                str(point): {key: round(statistics.mean(run[point][key] for run in runs), 2)
                             for key in ("gems", "clues", "hosts", "confirmed")} for point in BUDGETS}
    return table


def ablation_experiment():
    """Same budget, one mechanism removed at a time, plus two scripted fixed-plan stand-ins."""
    table = {}
    rows = ["single pass", "fixed plan", "continuous, no term mining", "continuous, no expansion",
            "continuous, no site memory", "continuous"]
    for row in rows:
        gems, clues, used = [], [], []
        for environment in world.ENVIRONMENTS:
            for seed in seeds():
                pages = world.build_world(environment, seed)
                index = world.search_index(pages)
                if row == "single pass":
                    found, reads = scripted_fixed_plans(pages, index, 10, seed, ["t0"], 0)
                elif row == "fixed plan":
                    found, reads = scripted_fixed_plans(pages, index, 300, seed,
                                                        ["t0", "t1", "t2", "t3", "t4"], 2)
                else:
                    found = crawl(pages, index, frontier.SELECTOR_MIX, 600, seed,
                                  mine_terms="no term" not in row, expand="no expansion" not in row,
                                  weight=0.0 if "no site memory" in row else frontier.TRACK_WEIGHT)[300]
                    reads = 300
                gems.append(found["gems"])
                clues.append(found["clues"])
                used.append(reads)
        table[row] = {"gems": summarise(gems), "clues": summarise(clues),
                      "pages read": round(statistics.mean(used))}
    return table


def make_document(rng, words):
    return [f"w{int(len(words) * rng.random() ** 2)}" for _ in range(rng.randint(150, 500))]


def dedup_experiment():
    """Copies (identical, header added, edited, truncated) against distinct pages on one subject."""
    rng = random.Random(7)
    words = range(1500)
    copies, distinct = [], []
    for _ in range(150):
        page = make_document(rng, words)
        edited = [word if rng.random() > 0.03 else "changed" for word in page]
        copies += [(page, page), (page, ["reprinted"] + page), (page, edited),
                   (page, page[:int(len(page) * 0.75)])]
        boiler = make_document(rng, words)[:60]
        distinct += [(page, make_document(rng, words)), (page, make_document(rng, words)),
                     (boiler + page[:200], boiler + make_document(rng, words)[:200])]
    table = {}
    for name, threshold in [("8-word windows every 4th word (existing skill)", 0.6),
                            ("5-word sketch", 0.3), ("5-word sketch", 0.5), ("5-word sketch", 0.7)]:
        def same(pair):
            first, second = " ".join(pair[1]), " ".join(pair[0])
            if name.startswith("8-word"):
                mine = {" ".join(pair[1][at:at + 8]) for at in range(0, max(len(pair[1]) - 7, 0), 4)}
                theirs = {" ".join(pair[0][at:at + 8]) for at in range(0, max(len(pair[0]) - 7, 0), 4)}
                return bool(mine) and len(mine & theirs) / len(mine) > threshold
            return evidence.overlap(evidence.sketch(first), evidence.sketch(second)) >= threshold
        caught = sum(same(pair) for pair in copies)
        wrong = sum(same(pair) for pair in distinct)
        table[f"{name}, threshold {threshold}"] = {
            "copies caught": f"{caught}/{len(copies)}", "distinct pages wrongly merged": f"{wrong}/{len(distinct)}"}
    return table


def strategy_experiment():
    """Eight search strategies whose yield wears out at different speeds and sometimes revives."""
    arms = [f"arm{number}" for number in range(8)]
    policies = ["fixed rotation", "random", "best mean so far", "Thompson (no discount)",
                "Thompson, discount 0.9", "UCB1 (shipped)"]
    table = {}
    for name, churn in [("slow drift", 60), ("fast drift", 15)]:
        totals = {policy: [] for policy in policies}
        run_strategy_world(arms, policies, totals, churn)
        for policy in policies:
            table.setdefault(policy, {})[name] = summarise(totals[policy])
    return table


def run_strategy_world(arms, policies, totals, churn):
    for seed in range(100):
        setup = random.Random(seed)
        base = {arm: setup.uniform(0.2, 6.0) for arm in arms}
        wear = {arm: setup.uniform(0.9, 0.995) for arm in arms}
        for policy in policies:
            rng, level, history, total = random.Random(seed + 1), dict(base), [], 0
            for turn in range(400):
                if policy == "fixed rotation":
                    arm = arms[turn % len(arms)]
                elif policy == "random":
                    arm = rng.choice(arms)
                elif policy == "best mean so far":
                    arm = best_mean(arms, history)
                elif policy == "UCB1 (shipped)":
                    arm = frontier.choose_arm(arms, history[-200:])
                else:
                    arm = thompson(arms, history[-200:], rng, 0.9 if "0.9" in policy else 1.0)
                gain = int(level[arm]) + (1 if rng.random() < level[arm] % 1 else 0)
                level[arm] *= wear[arm]
                if turn % churn == churn - 1:
                    level[rng.choice(arms)] = rng.uniform(2.0, 6.0)
                history.append((arm, gain))
                total += gain
            totals[policy].append(total)


def best_mean(arms, history):
    seen = {arm: [gain for name, gain in history if name == arm] for arm in arms}
    for arm in arms:
        if not seen[arm]:
            return arm
    return max(arms, key=lambda arm: statistics.fmean(seen[arm]))


def thompson(arms, history, rng, discount):
    hits, misses, weight = dict.fromkeys(arms, 0.0), dict.fromkeys(arms, 0.0), 1.0
    for arm, gain in reversed(history):
        hits[arm] += weight * gain / (gain + 2.0)
        misses[arm] += weight * 2.0 / (gain + 2.0)
        weight *= discount
    return max(arms, key=lambda arm: rng.betavariate(1.0 + hits[arm], 1.0 + misses[arm]))


def idea_landscape(seed):
    """Components with domains, weak additive value and rare three-part combinations worth finding."""
    rng = random.Random(seed)
    pool = {slot: [{"id": f"{slot}{number}", "slot": slot, "domain": f"d{number % 5}", "age": 0}
                   for number in range(14)] for slot in ["problem", "audience", "mechanism", "format",
                                                         "distribution"]}
    worth = {part["id"]: rng.random() for parts in pool.values() for part in parts}
    gems = [tuple(rng.choice(pool[slot])["id"] for slot in evolution.CORE_SLOTS) for _ in range(25)]
    return pool, worth, gems


def score_recipe(genes, worth, gems, rng):
    """Noisy judged quality. A shared pair of a gem gives a hint; all three give the jump."""
    quality = statistics.fmean(worth[part] for part in genes.values())
    matched = max(sum(1 for part in gem if part in genes.values()) for gem in gems)
    return quality + {0: 0.0, 1: 0.0, 2: 0.6, 3: 2.0}[matched] + rng.gauss(0, 0.2)


def evolve_once(policy, pool, worth, gems, seed, generations=25, size=20):
    # offset so the policy never replays the random stream that built the landscape
    rng = random.Random(seed + 100_000)
    popularity = {slot: [1 / (rank + 1) ** 1.5 for rank in range(len(parts))] for slot, parts in pool.items()}
    ideas, used, found = [], set(), set()
    for generation in range(generations):
        if policy == "conventional association (modelled)":
            made = [{"genes": {slot: rng.choices(pool[slot], popularity[slot])[0]["id"] for slot in pool}}
                    for _ in range(size)]
        elif policy == "uniform random":
            made = [{"genes": {slot: rng.choice(pool[slot])["id"] for slot in pool}} for _ in range(size)]
        else:
            parents = []
            if policy == "breed the top scorers":
                parents = sorted(ideas, key=lambda idea: -idea["quality"])[:12]
            elif policy == "Pareto (quality, novelty)":
                parents = evolution.pareto_front(ideas, ["quality", "novelty"])[:12]
            elif policy == "MAP-Elites":
                elites = list(evolution.archive_elites(ideas).values())
                parents = rng.sample(elites, min(12, len(elites)))
            elif policy == "Scour mix (shipped)":
                parents = evolution.select_parents(ideas, rng)
            made = evolution.recipes(pool, parents, used, size, rng, ideas, evolution.GENE_OPERATORS)
        previous = [idea["genes"] for idea in ideas]
        for number, recipe in enumerate(made):
            recipe.setdefault("operator", "sampled")
            genes = recipe["genes"]
            used |= evolution.pairs_of(genes)
            found |= {gem for gem in gems if all(part in genes.values() for part in gem)}
            quality = score_recipe(genes, worth, gems, rng)
            ideas.append({"id": f"{generation}-{number}", "genes": genes, "quality": quality,
                          "operator": recipe["operator"], "slot": recipe.get("slot"),
                          "novelty": evolution.novelty(genes, previous[-200:]),
                          "state": "rejected" if quality < 0.4 else "speculative",
                          "behaviour": {"mechanism": genes.get("mechanism"), "audience": genes.get("audience")}})
    return {"gems": len(found), "niches": len(evolution.archive_elites(ideas)),
            "distinct": len({tuple(sorted(idea["genes"].values())) for idea in ideas}), "pairs": len(used)}


def evolution_experiment():
    policies = ["conventional association (modelled)", "uniform random", "pair-coverage only",
                "breed the top scorers", "Pareto (quality, novelty)", "MAP-Elites", "Scour mix (shipped)"]
    table = {}
    for policy in policies:
        runs = [evolve_once(policy, *idea_landscape(seed), seed) for seed in seeds()]
        table[policy] = {key: summarise([run[key] for run in runs])
                         for key in ("gems", "niches", "distinct", "pairs")}
    return table


def markdown_table(rows):
    columns = list(next(iter(rows.values())))
    lines = ["| variant | " + " | ".join(columns) + " |", "|---" * (len(columns) + 1) + "|"]
    lines += [f"| {name} | " + " | ".join(str(row[column]) for column in columns) + " |"
              for name, row in rows.items()]
    return "\n".join(lines)


def main(only):
    experiments = {"traversal": traversal_experiment, "ablation": ablation_experiment,
                   "dedup": dedup_experiment, "strategy": strategy_experiment,
                   "evolution": evolution_experiment}
    for name, run in experiments.items():
        if only and name not in only:
            continue
        started = time.time()
        result = run()
        seconds = round(time.time() - started, 1)
        record = {"experiment": name, "seeds": f"{FIRST_SEED}-{FIRST_SEED + SEEDS - 1}", "seconds": seconds, "result": result}
        (HERE / "results" / f"{name}.json").write_text(json.dumps(record, indent=1), "utf-8")
        print(f"\n## {name} ({seconds}s)")
        if name == "traversal":
            for point in BUDGETS:
                rows = {}
                for key, value in result.items():
                    environment, strategy = key.split("|")
                    rows.setdefault(strategy, {})[environment] = value[str(point)]["gems"]
                print(f"\nHidden opportunities found (of {world.GEMS}) after {point} reads")
                print(markdown_table(rows))
        else:
            print(markdown_table(result))

# ===== 3. RUN: what executes when this file is used =====
if __name__ == "__main__":
    main(sys.argv[1:])
