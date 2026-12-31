# FILE: report.py
# WHAT: Looking at a run: resume briefing, milestones, outputs, audits, strategy changes, import.
# ROLE: entrances
# TALKS TO: store.py, workspace.py, evaluation.py, exports.py, evidence.py
# EDIT HERE: the sections of the resume briefing.

# ===== 1. SETUP: imports, settings, connections, tools =====
import argparse
import json
import random
import shutil
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / "rules"), str(SCRIPTS / "connections")]
import evaluation  # noqa: E402
import evidence  # noqa: E402
import exports  # noqa: E402
import store  # noqa: E402
import workspace  # noqa: E402

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def brief(args):
    """Everything a fresh context needs to carry on, read from disk rather than memory."""
    database = store.open_run(args.run)
    snapshot = store.snapshot(database)
    nodes = evaluation.index_nodes(snapshot)
    print(f"Objective: {store.setting(database, 'objective')}")
    for constraint in store.setting(database, "constraints", []):
        print(f"Constraint: {constraint}")
    print("Paused by user." if store.setting(database, "paused") else "Not paused.")
    print(json.dumps(evaluation.metrics(snapshot), indent=1))
    subjects = [row for row in snapshot["node"] if row["kind"] in evaluation.SUBJECT_KINDS]
    print(f"\nIdeas and opportunities (latest 25 of {len(subjects)}):")
    for row in subjects[-25:]:
        stand = evaluation.standing(snapshot, nodes, row["id"])
        print(f"  {row['id']} [{stand['status']}; evidence {stand['confidence']}] {row['title']}")
    for row in store.events(database, "milestone")[-1:]:
        print(f"\nLast milestone {row['data']['when']}: {row['data']['note']}")
    print(f"\nContinue with: scour.py next {args.run}")


def milestone(args):
    database = store.open_run(args.run)
    print(workspace.record_milestone(database, args.run, args.note))
    print(f"\nNotebook: {Path(args.run) / 'notebook.html'}")


def publish(args):
    database = store.open_run(args.run)
    workspace.publish(database, args.run)
    print(f"Written to {args.run}: notebook.html, data.js, graph.canvas, canvas/, notes/, export/scour.json")


def audit(args):
    """Recurring integrity check: database, links, quotes, warnings and uncheckable claims."""
    database = store.open_run(args.run)
    problems = store.integrity_problems(database)
    for row in store.nodes(database, "source"):
        if row["data"].get("warnings"):
            print(f"note: {row['id']} contains instructions aimed at an AI: {row['data']['warnings']}")
    for row in store.nodes(database, "finding"):
        source = store.node(database, row["data"]["source"])["data"]
        if source["fidelity"] in ("snippet", "metadata"):
            print(f"note: {row['id']} rests only on a {source['fidelity']}; open the source")
    for problem in problems:
        print(f"PROBLEM: {problem}")
    print(f"audit: {len(problems)} problem(s)")
    raise SystemExit(1 if problems else 0)


def numbers(args):
    """The ledger: every recorded figure with its source and how much of the source was seen."""
    database = store.open_run(args.run)
    print("| number(s) | claim | source | seen | url |\n|---|---|---|---|---|")
    for row in store.nodes(database, "finding"):
        found = sorted(evidence.numbers(row["title"]))
        if found:
            source = store.node(database, row["data"]["source"])["data"]
            claim = row["title"].replace("|", "/")
            print(f"| {', '.join(found)} | {row['id']} {claim} | {row['data']['source']} | {source['fidelity']} "
                  f"| {source['url']} |")


def strategy(args):
    """Show what pays off, or change how the frontier is walked (kept only if it finds more)."""
    database = store.open_run(args.run)
    current = store.setting(database, "strategy")
    if args.mix or args.disable:
        changed = {"version": current["version"] + 1,
                   "mix": args.mix.split(",") if args.mix else current["mix"],
                   "disabled": sorted(set(current["disabled"]) | set(args.disable or []))}
        store.set_setting(database, "strategy", changed)
        store.add_event(database, "strategy", "change",
                        {"version": changed["version"], "previous": current, "why": args.why})
        print(f"Strategy v{changed['version']} in use. It is rolled back if it yields less.")
        return
    print(f"v{current['version']} mix={current['mix']} disabled={current['disabled']}")
    print("| strategy or site | tasks | that found something |\n|---|---|---|")
    for name, (done, useful) in sorted(store.cluster_record(database).items(), key=lambda item: -item[1][1]):
        print(f"| {name} | {done} | {useful} |")
    for event in store.events(database, "failure")[-10:]:
        print(f"failed: {event['subject']} '{event['data']['query']}': {event['data']['reason']}")


def blind(args):
    """Anonymous shuffled ideas for a separate critic or a person; the answer key stays apart."""
    database = store.open_run(args.run)
    sheet, key = exports.blind_sheet(store.snapshot(database), random.Random(args.seed))
    workspace.write(Path(args.run) / "blind" / "review.md", sheet)
    workspace.write(Path(args.run) / "blind" / "key.json", json.dumps(key, indent=1))
    print(f"Give only {Path(args.run) / 'blind' / 'review.md'} to the reviewer.")


def probe(args):
    """What this machine offers, so the run picks a mode that exists. Subagents can only be told by the agent."""
    database = store.open_run(args.run)
    found = {name: bool(shutil.which(name)) for name in
             ("claude", "codex", "hermes", "omp", "ollama", "yt-dlp", "pdftotext")}
    store.set_setting(database, "capabilities", found)
    print("On PATH: " + (", ".join(name for name, there in found.items() if there) or "none of them"))
    clients = [name for name in ("claude", "codex", "hermes", "omp") if found[name]]
    print("Mode A (subagents): if your runtime can start them.")
    print("Mode B (parallel scripts): always available: fetch --queued, collect, several --worker names.")
    print(f"Separate-process branches for diverge.py run: {', '.join(clients) or 'no known agent CLI found'}")
    print("Mode C (one context, one task at a time): always works.")
    if not found["yt-dlp"]:
        print("No yt-dlp: video transcripts are unavailable. Say so; do not describe videos as watched.")


def methods(args):
    """Carry what was learned about where to look into a file that later runs can load."""
    database, path = store.open_run(args.run), Path(args.file)
    saved = json.loads(path.read_text("utf-8")) if path.exists() else {"methods": {}, "platforms": {}}
    for row in store.nodes(database, "method"):
        saved["methods"][row["title"]] = row["data"].get("summary", "")
    for name, (done, useful) in store.cluster_record(database).items():
        if name in workspace.PLATFORMS:
            saved["platforms"].setdefault(name, {})[str(Path(args.run).resolve())] = [done, useful]
    workspace.write(path, json.dumps(saved, ensure_ascii=False, indent=1))
    print(f"{len(saved['methods'])} methods and {len(saved['platforms'])} platform records in {path}")


def restore(args):
    database = store.open_run(args.run, create=True)
    store.restore(database, json.loads(Path(args.file).read_text("utf-8")))
    print(f"Restored into {args.run}")


def parser():
    top = argparse.ArgumentParser(description="Inspect and publish a Scour run.")
    commands = top.add_subparsers(dest="command", required=True)
    for name, action in [("brief", brief), ("milestone", milestone), ("publish", publish), ("audit", audit),
                         ("numbers", numbers), ("strategy", strategy), ("blind", blind), ("import", restore),
                         ("probe", probe), ("methods", methods)]:
        sub = commands.add_parser(name)
        sub.set_defaults(action=action)
        sub.add_argument("run")
        if name == "milestone":
            sub.add_argument("--note", default="")
        if name == "strategy":
            sub.add_argument("--mix", help="comma list of relevance, oldest, newest, random, novelty, uncertainty")
            sub.add_argument("--disable", action="append", help="stop suggesting a platform")
            sub.add_argument("--why", default="")
        if name == "blind":
            sub.add_argument("--seed", type=int, default=0)
        if name == "methods":
            sub.add_argument("file")
        if name == "import":
            sub.add_argument("file")
    return top

# ===== 3. RUN: what executes when this file is used =====
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    arguments = parser().parse_args()
    arguments.action(arguments)
