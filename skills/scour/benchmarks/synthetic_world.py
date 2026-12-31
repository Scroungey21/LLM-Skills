# FILE: synthetic_world.py
# WHAT: Generates seeded fake webs with hidden opportunities and the traps real research meets.
# ROLE: benchmarks
# TALKS TO: nothing
# EDIT HERE: ENVIRONMENTS (the shapes of web that are generated).

# ===== 1. SETUP: imports, settings, connections, tools =====
import random

TOPICS, PAGES_PER_TOPIC, HOSTS_PER_TOPIC, GEMS = 30, 40, 4, 12
# locality: share of links staying in the topic. spam: share of attractive empty pages.
# hidden: how many of a gem's three clues sit behind unusual terms or another language.
ENVIRONMENTS = {
    "clustered": {"locality": 0.9, "spam": 0.10, "hidden": 1, "links": 4},
    "scattered": {"locality": 0.3, "spam": 0.10, "hidden": 1, "links": 4},
    "spam-heavy": {"locality": 0.7, "spam": 0.40, "hidden": 1, "links": 4},
    "content-farms": {"locality": 0.7, "spam": 0.40, "hidden": 1, "links": 4, "farms": True},
    "buried": {"locality": 0.85, "spam": 0.15, "hidden": 2, "links": 2},
}

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def build_world(environment, seed):
    """pages: id -> {host, topic, links, clues, terms, blocked, copy_of, popularity}."""
    rng = random.Random(f"{environment}-{seed}")
    shape = ENVIRONMENTS[environment]
    total = TOPICS * PAGES_PER_TOPIC
    pages = []
    for number in range(total):
        topic = number // PAGES_PER_TOPIC
        site = rng.randrange(HOSTS_PER_TOPIC)
        spam = rng.random() < shape["spam"]
        if shape.get("farms"):
            # the same amount of spam, but concentrated in whole sites
            spam = site < round(shape["spam"] * HOSTS_PER_TOPIC) and rng.random() < 0.95
        pages.append({"host": f"{topic}-{site}", "topic": topic, "clues": set(),
                      "terms": {f"t{topic}"}, "spam": spam, "blocked": rng.random() < 0.08,
                      "popularity": rng.random() ** 3 + (0.5 if spam else 0.0), "links": [],
                      "foreign": rng.random() < 0.12})
    for number, page in enumerate(pages):
        for _ in range(rng.randint(1, shape["links"] * 2 - 1)):
            if rng.random() < shape["locality"]:
                target = page["topic"] * PAGES_PER_TOPIC + rng.randrange(PAGES_PER_TOPIC)
            else:
                target = rng.randrange(total)
            if target != number:
                page["links"].append(target)
    place_gems(pages, shape, rng)
    # syndicated copies: a different address, nothing new inside
    for number in rng.sample(range(total), total // 8):
        original = rng.randrange(total)
        if not pages[number]["clues"] and original != number:
            pages[number]["clues"] = set(pages[original]["clues"])
    return pages


def place_gems(pages, shape, rng):
    """A gem needs three clues. Some clues are reachable only by a term learned elsewhere."""
    honest = [number for number, page in enumerate(pages) if not page["spam"] and not page["blocked"]]
    for gem in range(GEMS):
        home = rng.randrange(TOPICS)
        near = [number for number in honest if pages[number]["topic"] in (0, home)]
        for part in range(3):
            if part < shape["hidden"]:
                target = rng.choice(honest)
                term = f"jargon{gem}-{part}"
                pages[target]["terms"].add(term)
                pages[target]["foreign"] = True
                for teacher in rng.sample(near, 2):
                    pages[teacher]["terms"].add(term)
            else:
                target = rng.choice(near)
            # two pages carry each clue, so a clue can be confirmed
            for holder in (target, rng.choice(honest)):
                pages[holder]["clues"].add((gem, part))


def search_index(pages):
    """term -> page ids by popularity. Foreign-language pages only answer their own jargon."""
    index = {}
    for number, page in enumerate(pages):
        for term in page["terms"]:
            if not page["foreign"] or term.startswith("jargon"):
                index.setdefault(term, []).append(number)
    for term, found in index.items():
        found.sort(key=lambda number: -pages[number]["popularity"])
    return index


def anchor_relevance(page, rng):
    """What a reader can guess from a link before opening it. Noisy, and spam games it."""
    truth = 0.55 if page["topic"] == 0 else 0.3
    truth += 0.2 if page["clues"] else 0.0
    truth += 0.45 if page["spam"] else 0.0
    return truth + rng.uniform(-0.25, 0.25)

# ===== 3. RUN: what executes when this file is used =====
# (none: imported by run_benchmarks.py)
