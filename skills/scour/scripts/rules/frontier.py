# FILE: frontier.py
# WHAT: Decides what to investigate next, which search strategy to use, and what to invent when nothing is left.
# ROLE: rules
# TALKS TO: nothing
# EDIT HERE: SELECTOR_MIX (traversal blend), LENSES and FAMILIES (ways to widen a saturated search).

# ===== 1. SETUP: imports, settings, connections, tools =====
import math

# Turn N of the frontier uses SELECTOR_MIX[N % len]. Chosen from benchmarks/RESULTS.md (experiment 1).
SELECTOR_MIX = ["relevance", "relevance", "oldest"]
# How strongly a site's own track record bends the guess made from a link (experiment 1).
TRACK_WEIGHT = 1.0
# How much UCB1 explores strategies it has tried little (experiment 4).
EXPLORE = 1.0
# Query families: different questions to ask about the same target.
FAMILIES = ["literal", "expert-terms", "complaints", "failures", "counter-evidence", "alternatives",
            "workarounds", "open-source", "data", "history"]
# Lenses used once a target has been searched in every obvious way.
LENSES = ["another language and region", "an adjacent industry", "an older period and its old names",
          "people who tried it and quit", "abandoned or discontinued versions", "a regional platform",
          "a very different audience", "academic or patent literature", "comment threads, not headlines",
          "substitutes that are not software or content", "a community with its own jargon",
          "what changed in the last 90 days"]

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def promise(task, record, weight):
    """Relevance guess corrected by what this site has actually delivered so far."""
    reads, useful = record.get(task["cluster"], (0, 0))
    return task["relevance"] + weight * ((useful + 1) / (reads + 2) - 0.5)


def choose_next(tasks, turn, record, rng, mix=SELECTOR_MIX, weight=TRACK_WEIGHT):
    """Pick one pending task. tasks are oldest first; record is cluster -> (reads, useful reads)."""
    if not tasks:
        return None
    selector = mix[turn % len(mix)]
    if selector == "oldest":
        return tasks[0]
    if selector == "newest":
        return tasks[-1]
    if selector == "random":
        return tasks[rng.randrange(len(tasks))]
    if selector == "novelty":
        return min(tasks, key=lambda task: (record.get(task["cluster"], (0, 0))[0], -task["relevance"]))
    if selector == "uncertainty":
        return max(tasks, key=lambda task: (task.get("uncertainty", 0), promise(task, record, weight)))
    return max(tasks, key=lambda task: (promise(task, record, weight), -task["depth"]))


def choose_arm(arms, history, explore=EXPLORE):
    """UCB1 over search strategies. history is [(arm, gain)]; untried strategies go first."""
    gains = {arm: [] for arm in arms}
    for arm, gain in history:
        if arm in gains:
            gains[arm].append(gain)
    for arm in arms:
        if not gains[arm]:
            return arm
    scale = explore * max(sum(gain for _, gain in history) / len(history), 1.0)
    return max(arms, key=lambda arm: sum(gains[arm]) / len(gains[arm])
               + scale * math.sqrt(2 * math.log(len(history)) / len(gains[arm])))


def review_strategy(gains_before, gains_after, minimum=20):
    """Should a strategy change be kept? Compares mean gain per task."""
    if len(gains_after) < minimum or len(gains_before) < minimum:
        return "undecided"
    mean_before = sum(gains_before) / len(gains_before)
    mean_after = sum(gains_after) / len(gains_after)
    variance = (sum((gain - mean_before) ** 2 for gain in gains_before) / len(gains_before)
                + sum((gain - mean_after) ** 2 for gain in gains_after) / len(gains_after))
    error = math.sqrt(variance / minimum) if variance else 0.0
    return "rollback" if mean_after < mean_before - error else "keep"


def gap_tasks(graph):
    """Work the graph itself asks for, as (kind, target, weight, subject). graph is a dict of lists."""
    tasks = [("verify", f"Explain the conflict between {left} and {right}: date, definition, sample, "
                        "place or interest?", 0.9, right) for left, right in graph["contradictions"]]
    tasks += [("disprove", f"Try to kill {ident}: competitors, substitutes, failures, costs, platform "
                           "rules, fake success claims", 0.9, ident) for ident in graph["unchallenged"]]
    tasks += [("prior-art", f"Find existing versions of {ident} under other names, in other languages, "
                            "open source and discontinued", 0.85, ident) for ident in graph["unsearched_ideas"]]
    tasks += [("evaluate", f"Reconsider rejected {idea}: new evidence touches its components", 0.8,
               idea.split()[0]) for idea in graph["reconsider"]]
    tasks += [("verify", f"Find an independent source for what supports {ident}, or evidence against it",
               0.6, ident) for ident in graph["single_source"]]
    tasks += [("connect", f"Is there a real relationship between {left} and {right}? Record it, or record "
                          "them as unrelated-to", 0.4, "") for left, right in graph["unlinked_pairs"]]
    return tasks


def expansion_tasks(objective, targets, round_number, rng, limit=12):
    """New directions when the frontier is thin. Always returns at least one task.

    targets are concept or entity titles. Every round adds a research-method task with a new key,
    so the list can never run dry and saturation never ends a run.
    """
    subjects = targets or [objective]
    plans = [(family, subject) for family in FAMILIES for subject in subjects]
    plans += [(lens, subject) for lens in LENSES for subject in subjects]
    rng.shuffle(plans)
    revisit = "" if round_number <= 1 else f" (round {round_number}: only material newer or unseen)"
    tasks = [("search", f"{how} | {subject}{revisit}", 0.5) for how, subject in plans[:limit]]
    tasks.append(("method", f"Round {round_number}: find a source, language, community or method not "
                            f"yet used for: {objective}", 0.55))
    return tasks

# ===== 3. RUN: what executes when this file is used =====
# (none: this file only decides; connections and entrances act)
