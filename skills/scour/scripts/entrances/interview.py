# FILE: interview.py
# WHAT: Asks the user what they are after, keeps the answers, and lets them tune the run.
# ROLE: entrances
# TALKS TO: store.py, workspace.py, tuning.py
# EDIT HERE: the questions live in assets/questions.json.

# ===== 1. SETUP: imports, settings, connections, tools =====
import argparse
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / "rules"), str(SCRIPTS / "connections")]
import store  # noqa: E402
import tuning  # noqa: E402
import workspace  # noqa: E402

# What an agent may set on a follow-up question of its own.
FOLLOWUP_EFFECTS = ["context", "constraint", "lead", "must_have"]

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def settings_of(database):
    return {name: store.setting(database, name, default) for name, default in
            (("profile", {}), ("custom_questions", []), ("constraints", []), ("objective_type", "general"),
             ("objective", ""))}


def questions(args):
    """The next few unanswered ones, with suggested answers. The agent puts them to the user."""
    database = store.open_run(args.run)
    settings, spec = settings_of(database), workspace.measures()
    pending = tuning.pending_questions(spec, settings, args.count, args.group)
    left = len(tuning.pending_questions(spec, settings, 1000, args.group))
    if not pending:
        print("Every question is answered. Add follow-ups with: interview.py ask")
        return
    print(f"Ask these now ({left} unanswered). Any answer in the user's own words is fine; 'skip' is allowed.")
    for item in pending:
        print(f"\n{item['id']} [{item['group']}] {item['ask']}")
        for number, option in enumerate(item["options"], 1):
            print(f"  {number}) {option}")


def answer(args):
    database = store.open_run(args.run)
    settings, spec = settings_of(database), workspace.measures()
    found = next((item for item in tuning.all_questions(spec, settings) if item["id"] == args.question), None)
    if not found:
        raise SystemExit(f"No question '{args.question}'")
    profile = {**settings["profile"], args.question: "" if args.text.lower() == "skip" else args.text}
    store.set_setting(database, "profile", profile)
    for target in tuning.leads(found, profile[args.question], settings["objective"]):
        cluster = target.split(" | ")[0]
        ident = store.add_task(database, "search", target, cluster=cluster, relevance=0.8)[0]
        print(f"{ident} new search opened by this answer: {target}")
    print(f"Saved {args.question}.")


def ask(args):
    """A follow-up that only this user's earlier answers make worth asking."""
    database = store.open_run(args.run)
    settings, spec = settings_of(database), workspace.measures()
    if any(item["id"] == args.question for item in tuning.all_questions(spec, settings)):
        raise SystemExit(f"'{args.question}' already exists")
    added = {"id": args.question, "group": "follow-up", "ask": args.text, "options": args.option or [],
             "effect": args.effect}
    store.set_setting(database, "custom_questions", settings["custom_questions"] + [added])
    print(f"Added {args.question}. Ask it, then: interview.py answer {args.run} {args.question} \"...\"")


def summary(args):
    """The brief: what was said, what is being assumed, and how it moved the line."""
    database = store.open_run(args.run)
    settings, spec = settings_of(database), workspace.measures()
    bank = tuning.all_questions(spec, settings)
    print(f"Objective: {settings['objective']}")
    for item in bank:
        if settings["profile"].get(item["id"]):
            print(f"  {item['id']}: {settings['profile'][item['id']]}")
    unanswered = [item["id"] for item in bank if not settings["profile"].get(item["id"])]
    print(f"Not answered ({len(unanswered)}), so assumed open: {', '.join(unanswered)}")
    print(f"Kinds allowed: {', '.join(tuning.categories(spec, settings))}")
    custom = store.nodes(database, "metric")
    for criterion in tuning.criteria(spec, settings, custom):
        if criterion.get("yours") or criterion.get("own"):
            limit = criterion.get("max", criterion.get("min"))
            print(f"Line {'set by your answer' if criterion.get('yours') else 'added'}: {criterion['name']} "
                  f"{'at most' if 'max' in criterion else 'at least'} {limit:g}")


def parser():
    top = argparse.ArgumentParser(description="Interview the user. RUN is the run folder.")
    commands = top.add_subparsers(dest="command", required=True)
    for name, action in [("questions", questions), ("answer", answer), ("ask", ask), ("summary", summary)]:
        sub = commands.add_parser(name)
        sub.set_defaults(action=action)
        sub.add_argument("run")
        if name == "questions":
            sub.add_argument("--count", type=int, default=4)
            sub.add_argument("--group")
        if name in ("answer", "ask"):
            sub.add_argument("question")
            sub.add_argument("text")
        if name == "ask":
            sub.add_argument("--option", action="append")
            sub.add_argument("--effect", default="context", choices=FOLLOWUP_EFFECTS)
    return top

# ===== 3. RUN: what executes when this file is used =====
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    arguments = parser().parse_args()
    arguments.action(arguments)
