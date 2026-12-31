# FILE: llm_arms.py
# WHAT: Runs the six research arms with a real agent CLI, then has ideas rated blind. Costs model usage.
# ROLE: benchmarks
# TALKS TO: your agent command; ../skills paths named in the arm prompts
# EDIT HERE: ARMS (what each arm is told) and DIMENSIONS.

# ===== 1. SETUP: imports, settings, connections, tools =====
import argparse
import json
import random
import shlex
import statistics
import subprocess
import sys
import time
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]
FINAL = ('\nWork in the current folder. When done, write ideas.json: a list of objects with "title", "summary", '
         '"evidence" (list of source URLs you actually opened) and nothing else. Give at most {limit} ideas.')
SCOUR = f"Use the skill at {SKILLS / 'scour' / 'SKILL.md'}. Work through at most {{tasks}} tasks. "
ARMS = {
    "single-pass": "Answer from one pass of thought and at most one search.",
    "aggregate": f"Use the skill at {SKILLS / 'aggregate-deep-research' / 'SKILL.md'} without asking questions.",
    "core": SCOUR + "Do not enable Divergence or Evolution.",
    "divergence": SCOUR + "Enable Divergence only (--diverge).",
    "evolution": SCOUR + "Enable Evolution only (--evolve).",
    "both": SCOUR + "Enable Divergence and Evolution (--diverge --evolve).",
}
DIMENSIONS = ["originality", "usefulness", "feasibility", "evidence support"]
JUDGE = ("Rate each idea 0-10 on: {dimensions}. You do not know how any idea was produced. Judge evidence "
         'support only from the links given. Reply with only JSON: {{"K1": {{"originality": 0, ...}}, ...}}\n\n'
         "Objective: {objective}\n\n{sheet}")

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def ask(command, prompt, folder, timeout):
    """One agent invocation in its own folder. Returns (stdout, seconds, succeeded)."""
    parts = [part.replace("{prompt}", prompt) for part in shlex.split(command)]
    started = time.time()
    print(f"llm_arms.ask: calling {parts[0]} in {folder}")
    try:
        done = subprocess.run(parts, input=None if "{prompt}" in command else prompt, cwd=folder, text=True,
                              encoding="utf-8", capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return "", time.time() - started, False
    return done.stdout, time.time() - started, done.returncode == 0


def run_arm(args, arm, repeat):
    folder = Path(args.out) / f"{arm}-{repeat}"
    folder.mkdir(parents=True, exist_ok=True)
    prompt = (f"Objective: {args.objective}\n" + ARMS[arm].format(tasks=args.tasks)
              + FINAL.format(limit=args.limit))
    _, seconds, succeeded = ask(args.agent, prompt, folder, args.timeout)
    try:
        ideas = json.loads((folder / "ideas.json").read_text("utf-8"))[:args.limit]
    except (OSError, ValueError):
        ideas, succeeded = [], False
    return {"arm": arm, "repeat": repeat, "seconds": round(seconds), "succeeded": succeeded, "ideas": ideas}


def blind_sheet(runs, rng):
    entries = [(run_number, idea) for run_number, run in enumerate(runs) for idea in run["ideas"]]
    rng.shuffle(entries)
    sheet = "\n\n".join(f"K{n}: {idea.get('title', '')}\n{idea.get('summary', '')}\nLinks: "
                        f"{', '.join(idea.get('evidence', [])) or 'none'}" for n, (_, idea) in enumerate(entries, 1))
    return sheet, {f"K{n}": run_number for n, (run_number, _) in enumerate(entries, 1)}


def judge(args, runs, rng):
    sheet, key = blind_sheet(runs, rng)
    folder = Path(args.out) / "judge"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "sheet.md").write_text(sheet, "utf-8")
    prompt = JUDGE.format(dimensions=", ".join(DIMENSIONS), objective=args.objective, sheet=sheet)
    reply, _, succeeded = ask(args.judge, prompt, folder, args.timeout)
    if not succeeded:
        raise SystemExit("The judge command failed; rate judge/sheet.md yourself")
    marks = json.loads(reply[reply.find("{"):reply.rfind("}") + 1])
    for ident, scores in marks.items():
        if ident in key:
            runs[key[ident]].setdefault("marks", []).append(scores)


def summarise(runs):
    table = []
    for arm in ARMS:
        mine = [run for run in runs if run["arm"] == arm]
        if not mine:
            continue
        row = {"arm": arm, "runs": len(mine), "failed": sum(not run["succeeded"] for run in mine),
               "ideas": statistics.mean(len(run["ideas"]) for run in mine),
               "linked": statistics.mean(sum(bool(idea.get("evidence")) for idea in run["ideas"]) for run in mine),
               "seconds": statistics.mean(run["seconds"] for run in mine)}
        for dimension in DIMENSIONS:
            values = [mark[dimension] for run in mine for mark in run.get("marks", []) if dimension in mark]
            row[dimension] = round(statistics.mean(values), 2) if values else None
        table.append(row)
    return table


def parser():
    top = argparse.ArgumentParser(description="Compare the arms. Every run and the judge cost model usage.")
    top.add_argument("--objective", required=True)
    top.add_argument("--agent", required=True, help='for example: "claude -p {prompt}"')
    top.add_argument("--judge", help="a separate command, ideally a different model")
    top.add_argument("--out", required=True)
    top.add_argument("--arms", default=",".join(ARMS))
    top.add_argument("--repeats", type=int, default=3)
    top.add_argument("--tasks", type=int, default=40, help="task budget for the Scour arms")
    top.add_argument("--limit", type=int, default=10)
    top.add_argument("--timeout", type=int, default=3600)
    top.add_argument("--seed", type=int, default=0)
    return top

# ===== 3. RUN: what executes when this file is used =====
if __name__ == "__main__":
    options = parser().parse_args()
    chooser = random.Random(options.seed)
    jobs = [(arm, repeat) for arm in options.arms.split(",") for repeat in range(options.repeats)]
    chooser.shuffle(jobs)
    results = [run_arm(options, arm, repeat) for arm, repeat in jobs]
    if options.judge:
        judge(options, results, chooser)
    report = {"config": vars(options), "finished": time.strftime("%Y-%m-%d %H:%M"), "summary": summarise(results),
              "runs": results}
    Path(options.out, "results.json").write_text(json.dumps(report, indent=1), "utf-8")
    json.dump(report["summary"], sys.stdout, indent=1)
    print()
