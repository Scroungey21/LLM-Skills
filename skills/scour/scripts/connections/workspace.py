# FILE: workspace.py
# WHAT: Writes a run's readable outputs to disk: notebook, canvases, notes, JSON export, milestones.
# ROLE: connections
# TALKS TO: store.py, exports.py, opportunity.py
# EDIT HERE: what publish() produces.

# ===== 1. SETUP: imports, settings, connections, tools =====
import json
import os
import shutil
import time
from pathlib import Path

import exports
import opportunity
import store

ASSETS = Path(__file__).resolve().parents[2] / "assets"
# Where searches can be made. Strategy memory is kept per name.
PLATFORMS = ["web-search", "hackernews", "github", "github-issues", "stackexchange", "wikipedia", "openalex",
             "steam-search", "steam-reviews", "apple-apps", "reddit", "youtube", "short-video",
             "forums", "marketplaces", "regional-platform"]

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def platform_history(path):
    """Saved platform records as (name, gain) pairs, at most 5 per platform so new evidence soon outweighs them."""
    history = []
    for name, runs in json.loads(Path(path).read_text("utf-8"))["platforms"].items():
        done, useful = (sum(column) for column in zip(*runs.values()))
        shown = min(done, 5)
        paid = round(shown * useful / max(done, 1))
        history += [(name, 1)] * paid + [(name, 0)] * (shown - paid)
    return history


def write(path, text):
    """Replace a file in one step, so a reader never sees half of it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    draft = path.with_name(path.name + ".part")
    draft.write_text(text, "utf-8")
    os.replace(draft, path)


def rubric_for(database):
    kind = store.setting(database, "objective_type", "general")
    return json.loads((ASSETS / "rubrics.json").read_text("utf-8"))[kind]


def measures():
    """The target line, the kinds of thing and the interview questions."""
    spec = json.loads((ASSETS / "measures.json").read_text("utf-8"))
    for name in ("questions", "audiences"):
        spec[name] = json.loads((ASSETS / f"{name}.json").read_text("utf-8"))
    return spec


def publish(database, folder, full=True):
    """Regenerate every output from one snapshot, so they cannot disagree with each other."""
    folder = Path(folder)
    snapshot = store.snapshot(database)
    generated = time.strftime("%Y-%m-%d %H:%M")
    spec = measures()
    data = exports.notebook_data(snapshot, rubric_for(database), generated, spec)
    write(folder / "data.js", exports.data_script(data))
    shutil.copyfile(ASSETS / "notebook.html", folder / "notebook.html")
    if not full:
        return data["metrics"]
    for name, canvas in exports.canvases(snapshot).items():
        write(folder / name, json.dumps(canvas, ensure_ascii=False, indent=1))
    write(folder / "opportunities.md", opportunity.table(opportunity.rank(snapshot, spec)))
    wanted = exports.notes(snapshot)
    for stale in (folder / "notes").glob("*.md"):
        if f"notes/{stale.name}" not in wanted:
            stale.unlink()
    for name, text in wanted.items():
        write(folder / name, text)
    write(folder / "export" / "scour.json", json.dumps(snapshot, ensure_ascii=False))
    return data["metrics"]


def record_milestone(database, folder, note=""):
    """Progress since the last milestone, kept in the database and in milestones.md."""
    metrics = publish(database, folder)
    earlier = store.events(database, "milestone")
    before = earlier[-1]["data"]["metrics"] if earlier else {}
    changes = {name: round(value - before.get(name, 0), 2) for name, value in metrics.items()
               if value != before.get(name, 0)}
    number = len(earlier) + 1
    when = time.strftime("%Y-%m-%d %H:%M")
    store.add_event(database, "milestone", str(number),
                    {"number": number, "when": when, "note": note, "metrics": metrics, "changes": changes})
    lines = [f"## Milestone {number} ({when})", "", note or "(no note)", "",
             "| measure | now | change |", "|---|---|---|"]
    lines += [f"| {name} | {value} | {changes.get(name, 0):+g} |" for name, value in metrics.items()]
    path = Path(folder) / "milestones.md"
    old = path.read_text("utf-8") if path.exists() else "# Milestones\n"
    write(path, old + "\n" + "\n".join(lines) + "\n")
    publish(database, folder)
    return "\n".join(lines)

# ===== 3. RUN: what executes when this file is used =====
# (none: imported by the entrances)
