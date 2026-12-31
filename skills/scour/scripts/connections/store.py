# FILE: store.py
# WHAT: The only file that opens the research database. Nodes, edges, tasks, events and saved pages.
# ROLE: connections
# TALKS TO: evidence.py
# EDIT HERE: SCHEMA, PREFIXES (new node kinds) and LEASE_SECONDS.
# KEYS: node unique (kind, key) | task unique (kind, key) | edge unique (source, relation, target)
# SCALES BY: WAL mode and BEGIN IMMEDIATE task claims, so several processes on one machine can share a run.
# WHY LONG: one file owns every table, so no other file needs to know SQL.

# ===== 1. SETUP: imports, settings, connections, tools =====
import contextlib
import json
import sqlite3
import time
from pathlib import Path

import evidence

DATABASE = "scour.db"
LEASE_SECONDS = 45 * 60
MAX_ATTEMPTS = 3
PREFIXES = {"objective": "OB", "source": "S", "finding": "F", "entity": "E", "concept": "C",
            "component": "D", "recipe": "R", "idea": "I", "opportunity": "O", "hypothesis": "H",
            "question": "Q", "method": "M", "frame": "FR", "metric": "K", "audience": "AU"}
RELATIONS = ["discovered-from", "mentions", "supports", "contradicts", "derived-from", "variant-of",
             "competes-with", "solves", "depends-on", "combines-with", "inspired-by", "failed-because",
             "requires-investigation", "duplicate-of", "related-to", "unrelated-to"]
STATES = ["pending", "investigating", "investigated", "duplicate", "inaccessible", "deferred", "irrelevant"]
# Words in a page shorter than this are too few to call two pages copies of each other.
COPY_MINIMUM_WORDS = 40
SCHEMA = """
CREATE TABLE IF NOT EXISTS node(id TEXT PRIMARY KEY, kind TEXT NOT NULL, key TEXT NOT NULL,
  title TEXT NOT NULL, data TEXT NOT NULL, task TEXT, created REAL NOT NULL, UNIQUE(kind, key));
CREATE TABLE IF NOT EXISTS edge(source TEXT NOT NULL, relation TEXT NOT NULL, target TEXT NOT NULL,
  note TEXT NOT NULL, created REAL NOT NULL, PRIMARY KEY(source, relation, target));
CREATE TABLE IF NOT EXISTS task(id TEXT PRIMARY KEY, kind TEXT NOT NULL, key TEXT NOT NULL,
  target TEXT NOT NULL, subject TEXT NOT NULL, cluster TEXT NOT NULL, state TEXT NOT NULL,
  relevance REAL NOT NULL, depth INTEGER NOT NULL, sightings INTEGER NOT NULL, worker TEXT,
  lease REAL, attempts INTEGER NOT NULL, gain INTEGER, reason TEXT, searched TEXT,
  created REAL NOT NULL, finished REAL, UNIQUE(kind, key));
CREATE INDEX IF NOT EXISTS task_state ON task(state, relevance);
CREATE INDEX IF NOT EXISTS node_task ON node(task);
CREATE TABLE IF NOT EXISTS page(source TEXT PRIMARY KEY, text TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sketch(hash TEXT NOT NULL, source TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS sketch_hash ON sketch(hash);
CREATE TABLE IF NOT EXISTS event(number INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL,
  subject TEXT NOT NULL, data TEXT NOT NULL, created REAL NOT NULL);
CREATE TABLE IF NOT EXISTS setting(name TEXT PRIMARY KEY, value TEXT NOT NULL);
"""
TABLES = ["node", "edge", "task", "page", "sketch", "event", "setting"]

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def open_run(folder, create=False):
    """Connect to a run. The database is the single source of truth for everything else."""
    path = Path(folder) / DATABASE
    if not create and not path.exists():
        raise SystemExit(f"{folder} is not a Scour run. Start with: scour.py init {folder} --objective ...")
    path.parent.mkdir(parents=True, exist_ok=True)
    database = sqlite3.connect(path, timeout=60, isolation_level=None)
    database.row_factory = sqlite3.Row
    database.execute("PRAGMA journal_mode=WAL")
    database.executescript(SCHEMA)
    return database


@contextlib.contextmanager
def transaction(database):
    """All or nothing, with the write lock taken first so two workers cannot claim one task."""
    if database.in_transaction:
        yield
        return
    database.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        database.execute("ROLLBACK")
        raise
    database.execute("COMMIT")


def setting(database, name, default=None):
    row = database.execute("SELECT value FROM setting WHERE name=?", (name,)).fetchone()
    return json.loads(row["value"]) if row else default


def set_setting(database, name, value):
    database.execute("INSERT INTO setting VALUES(?,?) ON CONFLICT(name) DO UPDATE SET value=excluded.value",
                     (name, json.dumps(value, ensure_ascii=False)))


def add_node(database, kind, title, data=None, task=None, key=None):
    """Returns (id, created). The same kind and key is the same node: exact duplicates merge."""
    key = key or evidence.text_key(title)
    with transaction(database):
        row = database.execute("SELECT id FROM node WHERE kind=? AND key=?", (kind, key)).fetchone()
        if row:
            return row["id"], False
        number = setting(database, f"count:{kind}", 0) + 1
        set_setting(database, f"count:{kind}", number)
        ident = f"{PREFIXES[kind]}{number}"
        database.execute("INSERT INTO node VALUES(?,?,?,?,?,?,?)",
                         (ident, kind, key, title, json.dumps(data or {}, ensure_ascii=False), task,
                          time.time()))
    return ident, True


def node(database, ident):
    row = database.execute("SELECT * FROM node WHERE id=?", (ident,)).fetchone()
    return {**dict(row), "data": json.loads(row["data"])} if row else None


def nodes(database, kind):
    found = database.execute("SELECT * FROM node WHERE kind=? ORDER BY created, id", (kind,))
    return [{**dict(row), "data": json.loads(row["data"])} for row in found]


def change_node(database, ident, **changes):
    with transaction(database):
        current = node(database, ident)
        if not current:
            raise SystemExit(f"No node {ident}")
        database.execute("UPDATE node SET data=? WHERE id=?",
                         (json.dumps({**current["data"], **changes}, ensure_ascii=False), ident))


def add_edge(database, source, relation, target, note=""):
    if relation not in RELATIONS:
        raise SystemExit(f"Unknown relation '{relation}'. Use one of: {', '.join(RELATIONS)}")
    for end in (source, target):
        if not node(database, end):
            raise SystemExit(f"No node {end}; a relationship needs two recorded things")
    database.execute("INSERT INTO edge VALUES(?,?,?,?,?) ON CONFLICT(source, relation, target) "
                     "DO UPDATE SET note=excluded.note WHERE excluded.note<>''", (source, relation, target, note,
                                                                                 time.time()))


def add_source(database, url, text, info, task=None):
    """Save a page once. Returns (id, created). A syndicated copy is linked, not counted again."""
    url = evidence.canonical_url(url)
    with transaction(database):
        ident, created = add_node(database, "source", info.get("title") or url, {}, task, key=url)
        old = node(database, ident)["data"]
        better = not created and evidence.FIDELITY_CAP[info["fidelity"]] > evidence.FIDELITY_CAP[old["fidelity"]]
        if not created and not better:
            return ident, False
        copy_of = find_copy(database, ident, text)
        data = {**old, **info, "url": url, "publisher": evidence.publisher(url), "copy_of": copy_of,
                "words": len(evidence.words(text)), "warnings": evidence.injection_signs(text)}
        change_node(database, ident, **data)
        database.execute("INSERT OR REPLACE INTO page VALUES(?,?)", (ident, text))
        if copy_of:
            add_edge(database, ident, "duplicate-of", copy_of)
    return ident, True


# SPLIT: one decision of its own, separate from the flow that uses it
def find_copy(database, ident, text):
    """Compare only with pages sharing one of this page's lowest window hashes, then remember it."""
    if len(evidence.words(text)) < COPY_MINIMUM_WORDS:
        return None
    mine = evidence.sketch(text)
    if not mine:
        return None
    low = [str(value) for value in mine[:24]]
    marks = ",".join("?" * len(low))
    found = database.execute(f"SELECT DISTINCT source FROM sketch WHERE hash IN ({marks}) AND source<>?",
                             (*low, ident)).fetchall()
    original = None
    for row in found:
        if evidence.overlap(mine, evidence.sketch(page_text(database, row["source"]))) >= evidence.COPY_THRESHOLD:
            original = node(database, row["source"])["data"].get("copy_of") or row["source"]
            break
    database.executemany("INSERT INTO sketch VALUES(?,?)", [(value, ident) for value in low])
    return original


def page_text(database, source):
    row = database.execute("SELECT text FROM page WHERE source=?", (source,)).fetchone()
    return row["text"] if row else ""


def add_task(database, kind, target, subject="", cluster="", relevance=0.5, depth=0, key=None):
    """Returns (id, created). Meeting a known task again counts as a sighting, not new work."""
    key = key or evidence.text_key(f"{subject} {target}")
    with transaction(database):
        row = database.execute("SELECT id FROM task WHERE kind=? AND key=?", (kind, key)).fetchone()
        if row:
            database.execute("UPDATE task SET sightings=sightings+1 WHERE id=?", (row["id"],))
            return row["id"], False
        number = setting(database, "count:task", 0) + 1
        set_setting(database, "count:task", number)
        ident = f"T{number}"
        database.execute("INSERT INTO task VALUES(?,?,?,?,?,?,'pending',?,?,1,NULL,NULL,0,NULL,NULL,NULL,?,NULL)",
                         (ident, kind, key, target, subject, cluster or kind, relevance, depth, time.time()))
    return ident, True


def take_task(database, worker, choose, kind=None):
    """Atomically hand one pending task to one worker. choose(candidates) is the traversal rule."""
    with transaction(database):
        reclaim_expired(database)
        wanted = "state='pending'" + (" AND kind=?" if kind else "")
        values = (kind,) if kind else ()
        best = database.execute(f"SELECT * FROM task WHERE {wanted} ORDER BY relevance DESC, created LIMIT 200",
                                values).fetchall()
        first = database.execute(f"SELECT * FROM task WHERE {wanted} ORDER BY created, id LIMIT 50",
                                 values).fetchall()
        candidates = {row["id"]: dict(row) for row in [*first, *best]}
        picked = choose(sorted(candidates.values(), key=lambda task: task["created"]))
        if not picked:
            return None
        database.execute("UPDATE task SET state='investigating', worker=?, lease=?, attempts=attempts+1 "
                         "WHERE id=?", (worker, time.time() + LEASE_SECONDS, picked["id"]))
    return task(database, picked["id"])


# SPLIT: crash recovery, a rule of its own
def reclaim_expired(database):
    """A crashed or forgotten worker's task returns to the queue, three times at most."""
    now = time.time()
    database.execute("UPDATE task SET state='deferred', reason='abandoned too often' "
                     "WHERE state='investigating' AND lease<? AND attempts>=?", (now, MAX_ATTEMPTS))
    database.execute("UPDATE task SET state='pending', worker=NULL WHERE state='investigating' AND lease<?", (now,))


def task(database, ident):
    row = database.execute("SELECT * FROM task WHERE id=?", (ident,)).fetchone()
    return dict(row) if row else None


def tasks(database, state=None):
    where = "WHERE state=?" if state else ""
    found = database.execute(f"SELECT * FROM task {where} ORDER BY created, id", (state,) if state else ())
    return [dict(row) for row in found]


def finish_task(database, ident, state, reason="", searched=()):
    """Gain is counted from what was actually recorded under the task, never self-reported."""
    if state not in STATES:
        raise SystemExit(f"Unknown state '{state}'. Use one of: {', '.join(STATES)}")
    with transaction(database):
        current = task(database, ident)
        if not current:
            raise SystemExit(f"No task {ident}")
        gain = database.execute("SELECT COUNT(*) FROM node WHERE task=? AND kind<>'source'", (ident,)).fetchone()[0]
        finished = None if state == "pending" else time.time()
        # a search is remembered under the platform it actually used, which is what strategy memory compares
        cluster = searched[0].split(":")[0] if searched and current["kind"] == "search" else current["cluster"]
        database.execute("UPDATE task SET state=?, reason=?, gain=?, searched=?, finished=?, cluster=? WHERE id=?",
                         (state, reason, gain, json.dumps(list(searched), ensure_ascii=False), finished, cluster,
                          ident))
    return gain


def current_task(database, worker):
    """The task this worker holds, so what it records is credited to that task."""
    row = database.execute("SELECT id FROM task WHERE state='investigating' AND worker=? ORDER BY lease DESC",
                           (worker,)).fetchone()
    return row["id"] if row else None


def cluster_record(database):
    """cluster -> (tasks finished, tasks that yielded something). Fetching alone yields nothing, so it
    is left out; the analysis of the fetched page is what counts for its site."""
    found = database.execute("SELECT cluster, COUNT(*), SUM(gain>0) FROM task WHERE finished IS NOT NULL "
                             "AND kind<>'read' GROUP BY cluster")
    return {row[0]: (row[1], row[2] or 0) for row in found}


def add_event(database, kind, subject, data):
    database.execute("INSERT INTO event(kind, subject, data, created) VALUES(?,?,?,?)",
                     (kind, subject, json.dumps(data, ensure_ascii=False), time.time()))


def events(database, kind):
    found = database.execute("SELECT * FROM event WHERE kind=? ORDER BY number", (kind,))
    return [{**dict(row), "data": json.loads(row["data"])} for row in found]


def snapshot(database):
    """Everything a report, export or metric needs, read in one consistent transaction."""
    with transaction(database):
        found = {name: [dict(row) for row in database.execute(f"SELECT * FROM {name}")] for name in TABLES}
    for row in found["node"] + found["event"]:
        row["data"] = json.loads(row["data"])
    found["setting"] = {row["name"]: json.loads(row["value"]) for row in found["setting"]}
    return found


def restore(database, saved):
    """Load an exported snapshot into an empty run without losing any field."""
    if database.execute("SELECT COUNT(*) FROM node").fetchone()[0]:
        raise SystemExit("Import needs an empty run folder")
    with transaction(database):
        for name in TABLES:
            rows = saved[name]
            if name == "setting":
                rows = [{"name": key, "value": json.dumps(value, ensure_ascii=False)} for key, value in rows.items()]
            for row in rows:
                if isinstance(row.get("data"), dict | list):
                    row = {**row, "data": json.dumps(row["data"], ensure_ascii=False)}
                marks = ",".join("?" * len(row))
                database.execute(f"INSERT INTO {name}({','.join(row)}) VALUES({marks})", tuple(row.values()))


def integrity_problems(database):
    """Database corruption, dangling links, evidence whose quote no longer matches its page."""
    problems = [row[0] for row in database.execute("PRAGMA integrity_check") if row[0] != "ok"]
    dangling = database.execute("SELECT source, relation, target FROM edge WHERE source NOT IN (SELECT id FROM node) "
                                "OR target NOT IN (SELECT id FROM node)")
    problems += [f"dangling edge {row[0]} {row[1]} {row[2]}" for row in dangling]
    for finding in nodes(database, "finding"):
        page = page_text(database, finding["data"]["source"])
        if evidence.plain_text(finding["data"]["quote"]) not in evidence.plain_text(page):
            problems.append(f"{finding['id']}: quote no longer found in {finding['data']['source']}")
    return problems

# ===== 3. RUN: what executes when this file is used =====
# (none: imported by the entrances)
