# FILE: diverge.py
# WHAT: Optional Scour Divergence: isolated thinking frames that feed new tasks into the research graph.
# ROLE: entrances
# TALKS TO: store.py, frontier.py, evidence.py, evaluation.py
# EDIT HERE: BRIEF (what each isolated branch is told) and assets/frames.json.

# ===== 1. SETUP: imports, settings, connections, tools =====
import argparse
import json
import random
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / "rules"), str(SCRIPTS / "connections")]
import evaluation  # noqa: E402
import evidence  # noqa: E402
import frontier  # noqa: E402
import store  # noqa: E402

FRAMES = SCRIPTS.parent / "assets" / "frames.json"
# How isolated the branches really were. It is stored with every idea and must be reported.
ISOLATION = ["subagent", "separate-call", "fresh-context", "single-context"]
WORDS = ["harbor", "receipt", "choir", "ladder", "quarantine", "orchard", "ticket", "mirror", "rehearsal",
         "compost", "auction", "lighthouse", "apprentice", "queue", "seed", "stencil", "ferry", "alarm"]
BRIEF = """You are one isolated branch. You have not seen, and must not guess at, other branches.

Objective: {objective}
{constraints}
Your vantage point: {frame}
{extra}
Think it through from that vantage point, then give {count} directions worth RESEARCHING. A direction can
challenge an assumption of the objective. Skip the first three that come to mind. Do not rank or judge.

Reply with only JSON:
[{{"title": "short name", "summary": "what it is and why this vantage point sees it", "research": "first thing to check", "idea": true}}]
"idea" is true for a buildable concept and false for a question or angle to investigate.
"""

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def frames(database):
    """Shipped frames plus those this run invented."""
    found = json.loads(FRAMES.read_text("utf-8"))
    found.update({row["title"]: row["data"]["text"] for row in store.nodes(database, "frame")})
    return found


# SPLIT: one decision of its own, separate from the flow that uses it
def pick_frames(database, count, rng):
    """Unused frames first, then those whose ideas went on to earn evidence."""
    history = [(row["data"]["frame"], row["data"].get("kept", 0)) for row in store.nodes(database, "question")
               if "frame" in row["data"]]
    history += [(row["data"]["frame"], 1 + row["data"].get("kept", 0)) for row in store.nodes(database, "idea")
                if "frame" in row["data"]]
    names, chosen = sorted(frames(database)), []
    rng.shuffle(names)
    for _ in range(min(count, len(names))):
        chosen.append(frontier.choose_arm([name for name in names if name not in chosen], history))
    return chosen


def write_briefs(args):
    database = store.open_run(args.run)
    number = store.setting(database, "diverge_round", 0) + 1
    store.set_setting(database, "diverge_round", number)
    rng = random.Random(store.setting(database, "seed", 0) * 7919 + number)
    constraints = "".join(f"Constraint: {item}\n" for item in store.setting(database, "constraints", []))
    library, written = frames(database), []
    for name in pick_frames(database, args.count, rng):
        extra = f"Random words: {', '.join(rng.sample(WORDS, 3))}\n" if name == "random-collision" else ""
        path = Path(args.run) / "briefs" / f"round{number}-{name}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(BRIEF.format(objective=store.setting(database, "objective"), constraints=constraints,
                                     frame=library[name], extra=extra, count=args.ideas), "utf-8")
        written.append((name, path))
    print("Give each brief to its own subagent or fresh call, and nothing else. Then ingest each reply:")
    for name, path in written:
        print(f"  {path}\n    diverge.py ingest {args.run} reply.json --frame {name} --isolation <{'|'.join(ISOLATION)}>")
    return written


def ingest_reply(database, text, frame, isolation):
    """Record one branch's directions with their frame, and queue the research each one needs."""
    start, end = text.find("["), text.rfind("]")
    if start < 0 or end < start:
        raise SystemExit("The reply holds no JSON list")
    try:
        entries = json.loads(text[start:end + 1])
    except json.JSONDecodeError as error:
        raise SystemExit(f"The reply's JSON does not parse: {error}") from error
    new = 0
    for entry in entries:
        kind = "idea" if entry.get("idea") else "question"
        data = {"summary": entry.get("summary", ""), "frame": frame, "isolation": isolation, "state": "speculative"}
        ident, created = store.add_node(database, kind, entry["title"], data,
                                        store.current_task(database, "main"))
        if not created:
            continue
        new += 1
        planned = evaluation.followups(ident, entry["title"]) if kind == "idea" else []
        planned.append(("search", f"literal | {entry.get('research') or entry['title']}", 0.7))
        for task_kind, target, weight in planned:
            store.add_task(database, task_kind, target, ident, "literal" if task_kind == "search" else task_kind,
                           weight, key=evidence.text_key(f"{ident} {target}"))
    print(f"{frame}: {new} new of {len(entries)} (isolation: {isolation})")


def ingest(args):
    database = store.open_run(args.run)
    ingest_reply(database, Path(args.file).read_text("utf-8"), args.frame, args.isolation)


def run_isolated(args):
    """Each brief goes to a separate process of an agent CLI, so branches cannot see each other."""
    args.ideas = args.ideas or 6
    template = shlex.split(args.agent)
    template[0] = shutil.which(template[0]) or template[0]
    for name, path in write_briefs(args):
        prompt = path.read_text("utf-8")
        command = [part.replace("{prompt}", prompt) for part in template]
        piped = None if "{prompt}" in args.agent else prompt
        print(f"diverge.run_isolated: asking {command[0]} for frame {name}")
        done = subprocess.run(command, input=piped, capture_output=True, text=True, encoding="utf-8",
                              timeout=args.timeout)
        if done.returncode:
            print(f"{name}: the agent failed ({done.stderr.strip()[-200:]})")
            continue
        ingest_reply(store.open_run(args.run), done.stdout, name, "separate-call")


def add_frame(args):
    database = store.open_run(args.run)
    store.add_node(database, "frame", args.name, {"text": args.text})
    print(f"Frame '{args.name}' added to this run")


def parser():
    top = argparse.ArgumentParser(description="Scour Divergence (optional).")
    commands = top.add_subparsers(dest="command", required=True)
    for name, action in [("briefs", write_briefs), ("ingest", ingest), ("run", run_isolated), ("frame", add_frame)]:
        sub = commands.add_parser(name)
        sub.set_defaults(action=action)
        sub.add_argument("run")
        if name in ("briefs", "run"):
            sub.add_argument("--count", type=int, default=5)
            sub.add_argument("--ideas", type=int, default=6)
        if name == "run":
            sub.add_argument("--agent", required=True, help='for example: "claude -p {prompt}" or "codex exec -"')
            sub.add_argument("--timeout", type=int, default=600)
        if name == "ingest":
            sub.add_argument("file")
            sub.add_argument("--frame", required=True)
            sub.add_argument("--isolation", required=True, choices=ISOLATION)
        if name == "frame":
            sub.add_argument("name")
            sub.add_argument("text")
    return top

# ===== 3. RUN: what executes when this file is used =====
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    arguments = parser().parse_args()
    arguments.action(arguments)
