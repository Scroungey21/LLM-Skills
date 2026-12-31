# FILE: measure.py
# WHAT: Records demand, needs, competitors, channels, audiences and metrics, and shows the scorecard.
# ROLE: entrances
# TALKS TO: store.py, workspace.py, opportunity.py, evidence.py
# EDIT HERE: SIGNALS, the ways a person can show they want something.

# ===== 1. SETUP: imports, settings, connections, tools =====
import argparse
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / "rules"), str(SCRIPTS / "connections")]
import evidence  # noqa: E402
import opportunity  # noqa: E402
import store  # noqa: E402
import workspace  # noqa: E402

SIGNALS = ["ask", "complaint", "workaround", "paying"]
ACCOUNTS = ["genuine", "unknown", "seller", "bot"]

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def open_idea(args):
    database = store.open_run(args.run)
    row = store.node(database, args.idea)
    if not row or row["kind"] not in opportunity.SUBJECT_KINDS:
        raise SystemExit(f"No idea, opportunity or hypothesis {args.idea}")
    return database, row


def quoted(database, args, claim, derived=""):
    """The same gate as findings: the words must be in the saved page."""
    source = store.node(database, args.source)
    if not source or source["kind"] != "source":
        raise SystemExit(f"REJECTED: no source {args.source}. Fetch or add the page first.")
    problem = evidence.quote_problem(claim, args.quote, store.page_text(database, args.source),
                                     source["data"].get("published", ""), derived)
    if problem:
        raise SystemExit(f"REJECTED: {problem}")


def save_marked(database, args, title, mark, kind="observation"):
    data = {"source": args.source, "quote": args.quote, "kind": kind, "derived": "", "about": args.idea, **mark}
    ident = store.add_node(database, "finding", title, data, store.current_task(database, args.worker),
                           key=evidence.text_key(f"{args.idea} {args.source} {args.quote} {sorted(mark)}"))[0]
    store.add_edge(database, ident, "discovered-from", args.source)
    return ident


def signal(args):
    """One person seen asking, complaining, working around it or paying."""
    database, _ = open_idea(args)
    quoted(database, args, args.quote)
    mark = {"type": args.type, "match": args.match, "who": args.who, "account": args.account}
    ident = save_marked(database, args, f"{args.type} ({args.match}): {args.quote[:120]}", {"demand": mark})
    if args.account not in opportunity.NOT_PEOPLE:
        store.add_edge(database, ident, "supports", args.idea)
    print(f"{ident} recorded" + (" (a seller or bot is not counted)" if args.account in opportunity.NOT_PEOPLE else ""))


def need(args):
    """An industry's own work creating the need. Inferred, never counted as someone asking."""
    database, _ = open_idea(args)
    quoted(database, args, args.because)
    mark = {"industry": args.industry, "because": args.because}
    ident = save_marked(database, args, f"need in {args.industry}: {args.because}", {"need": mark}, "interpretation")
    store.add_edge(database, args.idea, "solves", ident, "inferred need")
    print(f"{ident} recorded as potential demand for {args.idea}")


def competitor(args):
    database, _ = open_idea(args)
    source = store.node(database, args.source)
    if not source or source["kind"] != "source":
        raise SystemExit(f"REJECTED: a competitor needs the page it was seen on; no source {args.source}")
    ident = store.add_node(database, "entity", args.name, {"summary": "existing alternative"},
                           store.current_task(database, args.worker))[0]
    store.add_edge(database, ident, "discovered-from", args.source)
    store.add_edge(database, ident, "competes-with", args.idea, f"{args.match} {args.state}")
    print(f"{ident} {args.name}: {args.match}, {args.state}")


def serve(args):
    """Who an idea is for. An idea can serve several; each is studied once and shared."""
    database, _ = open_idea(args)
    ident, created = store.add_node(database, "audience", args.name, {"summary": args.summary},
                                    store.current_task(database, args.worker))
    store.add_edge(database, args.idea, "solves", ident)
    print(f"{ident} {'recorded' if created else 'linked'}: {args.name}. Its layers will be queued for study.")


def layer(args):
    """One fact about one side of an audience: quoted from a page, or openly marked as a guess."""
    database = store.open_run(args.run)
    row = store.node(database, args.audience)
    names = [item["name"] for item in workspace.measures()["audiences"]["layers"]]
    if not row or row["kind"] != "audience" or args.layer not in names:
        raise SystemExit(f"Needs an audience id and a layer from: {', '.join(names)}")
    if args.source and not args.quote:
        raise SystemExit("A sourced layer needs --quote; leave --source out to record it as an assumption")
    if args.source:
        quoted(database, args, args.text)
    data = {"about": args.audience, "layer": args.layer, "source": args.source, "quote": args.quote,
            "kind": "sourced-claim" if args.source else "assumption", "derived": ""}
    # a guess is stored as an open question, so it can never be counted as a finding
    ident = store.add_node(database, "finding" if args.source else "question", f"{args.layer}: {args.text}",
                           data, store.current_task(database, args.worker),
                           key=evidence.text_key(f"{args.audience} {args.layer} {args.text}"))[0]
    store.add_edge(database, args.audience, "related-to", ident)
    print(f"{ident} {args.layer} of {args.audience} ({'sourced' if args.source else 'assumption'})")


def precedent(args):
    """Something that worked before, and the mechanism that made it work."""
    database, _ = open_idea(args)
    quoted(database, args, args.because)
    ident = save_marked(database, args, f"worked before because {args.because}",
                        {"precedent": {"because": args.because}}, "interpretation")
    store.add_edge(database, args.idea, "inspired-by", ident)
    print(f"{ident} recorded. To breed from it: evolve.py component {args.run} mechanism \"...\" --origin {ident}")


def channel(args):
    database, _ = open_idea(args)
    quoted(database, args, args.where)
    mark = {"where": args.where, "cost": args.cost}
    ident = save_marked(database, args, f"{args.cost} channel: {args.where}", {"channel": mark})
    store.add_edge(database, args.idea, "depends-on", ident)
    print(f"{ident} recorded")


def record(args):
    """A number for a metric: measured (quoted from a page) or an estimate with the name of who made it."""
    database, row = open_idea(args)
    if args.source:
        quoted(database, args, f"{args.value:g}", args.derived)
    measures = row["data"].get("measures", [])
    measures.append({"metric": args.metric, "value": args.value, "by": args.by, "source": args.source,
                     "quote": args.quote, "derived": args.derived, "basis": "sourced" if args.source else "estimate"})
    store.change_node(database, args.idea, measures=measures)
    print(f"{args.idea} {args.metric} = {args.value:g} ({'measured' if args.source else 'estimate'}, {args.by})")


def define(args):
    """A new way to measure. With --target it joins the line; it never replaces a shipped one."""
    database = store.open_run(args.run)
    if args.name in {item["name"] for item in workspace.measures()["golden"]}:
        raise SystemExit("That name is already on the line. A new metric needs its own name.")
    data = {"how": args.how, "better": args.better, "target": args.target, "sourced_only": args.sourced_only}
    ident, created = store.add_node(database, "metric", args.name, data, store.current_task(database, args.worker))
    print(f"{ident} {'defined' if created else 'already defined'}: {args.name}")


def categorise(args):
    database, _ = open_idea(args)
    allowed = workspace.measures()["categories"]
    if args.category not in allowed:
        raise SystemExit(f"Category must be one of: {', '.join(allowed)}")
    store.change_node(database, args.idea, category=args.category)
    print(f"{args.idea} is {args.category}")


def show_card(args):
    database, _ = open_idea(args)
    item = opportunity.card(store.snapshot(database), args.idea, workspace.measures())
    found, rivals = item["demand"], item["competition"]
    print(f"{item['id']} {item['title']} [{item['category']}] -> {item['verdict']}")
    print(f"Proven demand: {found['level']}; {found['exact']} exact, {found['variant']} variant, "
          f"{found['platforms']} platform(s), {found['paying']} paying; {found['unopened']} seen only in snippets")
    print(f"Potential demand (inferred): {item['potential']['level']}")
    for chain in item["potential"]["chains"]:
        print(f"  {chain}")
    ratio = "unknown" if rivals["ratio"] is None else f"{rivals['ratio']:g}"
    print(f"Competition ratio: {ratio}; uniqueness: {rivals['uniqueness']}; "
          + ", ".join(f"{rival['name']} ({rival['match']})" for rival in rivals["rivals"]))
    print("| criterion | state | seen | basis | next step |\n|---|---|---|---|---|")
    for result in item["criteria"]:
        step = "" if result["state"] == "pass" else result["how"]
        print(f"| {result['name']} | {result['state']} | {result['shown']} | {result['basis'] or ''} | {step} |")


def show_rank(args):
    database = store.open_run(args.run)
    print(opportunity.table(opportunity.rank(store.snapshot(database), workspace.measures())))


# WHY LONG: a flat table of every command and its arguments
def parser():
    top = argparse.ArgumentParser(description="Measure ideas. RUN is the run folder.")
    commands = top.add_subparsers(dest="command", required=True)

    def command(name, action, *arguments):
        sub = commands.add_parser(name)
        sub.set_defaults(action=action)
        sub.add_argument("run")
        sub.add_argument("--worker", default="main")
        for flags, options in arguments:
            sub.add_argument(*flags, **options)

    def option(*flags, **options):
        return flags, options

    idea, source = option("idea"), option("--source", required=True)
    quote = option("--quote", required=True)
    command("signal", signal, idea, source, quote, option("--type", required=True, choices=SIGNALS),
            option("--match", required=True, choices=["exact", "variant"]), option("--who", default=""),
            option("--account", default="unknown", choices=ACCOUNTS))
    command("audience", serve, idea, option("name"), option("--summary", default=""))
    command("layer", layer, option("audience"), option("layer"), option("--text", required=True),
            option("--source", default=""), option("--quote", default=""))
    command("precedent", precedent, idea, source, quote, option("--because", required=True))
    command("need", need, idea, source, quote, option("--industry", required=True),
            option("--because", required=True))
    command("competitor", competitor, idea, option("name"), source,
            option("--match", required=True, choices=["direct", "partial"]),
            option("--state", default="active", choices=["active", "weak", "abandoned"]))
    command("channel", channel, idea, option("where"), source, quote,
            option("--cost", required=True, choices=["free", "paid"]))
    command("record", record, idea, option("metric"), option("value", type=float), option("--by", required=True),
            option("--source", default=""), option("--quote", default=""), option("--derived", default=""))
    command("define", define, option("name"), option("--how", required=True),
            option("--better", required=True, choices=["high", "low"]), option("--target", type=float),
            option("--sourced-only", action="store_true"))
    command("category", categorise, idea, option("category"))
    command("card", show_card, idea)
    command("rank", show_rank)
    return top

# ===== 3. RUN: what executes when this file is used =====
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    arguments = parser().parse_args()
    arguments.action(arguments)
