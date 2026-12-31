# FILE: runner.py
# WHAT: An external loop that keeps an agent CLI working on a run while the user is away. Opt in only.
# ROLE: entrances
# TALKS TO: store.py
# EDIT HERE: PROMPT (what each invocation is told) and STALL_LIMIT.

# ===== 1. SETUP: imports, settings, connections, tools =====
import argparse
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / "rules"), str(SCRIPTS / "connections")]
import store  # noqa: E402

PROMPT = ("Continue the Scour research run in '{run}' using the skill at {skill}. Run: report.py brief, then "
          "repeat scour.py next, do the task, record it, scour.py done. Do 5 tasks, then stop.")
# This many invocations in a row that finish nothing means the agent cannot work. That is a real limit.
STALL_LIMIT = 4

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def finished_count(run):
    database = store.open_run(run)
    return sum(1 for task in store.tasks(database) if task["finished"]), store.setting(database, "paused")


# SPLIT: keeps its caller under the line cap
def loop(args):
    """Runs until paused, out of the time the user allowed, or unable to make progress."""
    template = shlex.split(args.agent)
    template[0] = shutil.which(template[0]) or template[0]  # finds claude.cmd and friends on Windows
    prompt = PROMPT.format(run=Path(args.run).resolve(), skill=SCRIPTS.parent / "SKILL.md")
    started, stalls, turns = time.time(), 0, 0
    while True:
        before, paused = finished_count(args.run)
        reason = ("paused by the user" if paused else
                  "the allowed hours are used up" if args.hours and time.time() - started > args.hours * 3600 else
                  "the allowed number of invocations is used up" if args.turns and turns >= args.turns else
                  f"no task finished in {STALL_LIMIT} invocations: check permissions, quota or the command"
                  if stalls >= STALL_LIMIT else "")
        if reason:
            break
        turns += 1
        command = [part.replace("{prompt}", prompt) for part in template]
        print(f"runner.loop: invocation {turns}, calling {command[0]}")
        try:
            done = subprocess.run(command, input=None if "{prompt}" in args.agent else prompt, text=True,
                                  encoding="utf-8", timeout=args.timeout)
            failed = done.returncode != 0
        except subprocess.TimeoutExpired:
            print("runner.loop: the invocation timed out")
            failed = True
        stalls = 0 if finished_count(args.run)[0] > before else stalls + 1
        if failed:
            time.sleep(min(args.pause * 2 ** stalls, 900))
    database = store.open_run(args.run)
    store.add_event(database, "runner-stopped", "runner", {"reason": reason, "invocations": turns})
    print(f"Runner stopped: {reason}. The research is saved and can be resumed.")


def parser():
    top = argparse.ArgumentParser(description="Keep an agent working on a run. You pay for every invocation.")
    top.add_argument("run")
    top.add_argument("--agent", required=True, help='for example: "claude -p {prompt}" or "codex exec -"')
    top.add_argument("--hours", type=float, default=0, help="0 means no time limit")
    top.add_argument("--turns", type=int, default=0, help="0 means no invocation limit")
    top.add_argument("--timeout", type=int, default=3600)
    top.add_argument("--pause", type=int, default=30)
    return top

# ===== 3. RUN: what executes when this file is used =====
if __name__ == "__main__":
    loop(parser().parse_args())
