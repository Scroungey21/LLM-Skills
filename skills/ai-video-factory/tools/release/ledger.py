#!/usr/bin/env python3
"""Release ledger for any channel (LEDGER.json, entries[] shape shared with HES and technews).

Commands:
  ledger.py add    --ledger LEDGER.json --entry entry.json   refuses duplicates (slug, source URL, event_key)
  ledger.py status --ledger LEDGER.json                       counts by status

A new entry is always status "draft" and privacy "private". Moving to "released" needs --confirm-live,
because the ledger is not proof that a video is live (the owner uploads by hand).
"""
import argparse, json, os, sys

STATUSES = {"draft", "ready_to_upload", "scheduled", "released", "reviewed"}


def load(path):
    if os.path.exists(path):
        return json.load(open(path, encoding="utf8"))
    return {"schema_version": "1.0", "purpose": "release ledger", "channel": "", "cadence": "", "entries": []}


def add(ledger, entry, confirm_live=False):
    for key in ("slug", "event_key"):
        for e in ledger["entries"]:
            if key in entry and e.get(key) == entry[key]:
                return f"refused: {key} '{entry[key]}' already in ledger"
    for e in ledger["entries"]:
        shared = set(entry.get("source_urls", [])) & set(e.get("source_urls", []))
        if shared:
            return f"refused: source URL already used by {e.get('slug')}"
    status = entry.get("status", "draft")
    if status not in STATUSES:
        return f"refused: unknown status {status}"
    if status == "released" and not confirm_live:
        return "refused: status 'released' needs --confirm-live (the ledger is not proof the video is live)"
    entry = {**entry, "status": status, "privacy": "private"}
    ledger["entries"].append(entry)
    return None


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("add"); a1.add_argument("--ledger", required=True); a1.add_argument("--entry", required=True); a1.add_argument("--confirm-live", action="store_true")
    a2 = sub.add_parser("status"); a2.add_argument("--ledger", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "status":
        led = load(a.ledger)
        counts = {}
        for e in led["entries"]:
            counts[e.get("status")] = counts.get(e.get("status"), 0) + 1
        print(json.dumps(counts, indent=2))
        return 0
    led = load(a.ledger)
    err = add(led, json.load(open(a.entry, encoding="utf8")), a.confirm_live)
    if err:
        print("FAIL", err)
        return 1
    json.dump(led, open(a.ledger, "w", encoding="utf8"), indent=2, ensure_ascii=False)
    print("OK: entry added")
    return 0


if __name__ == "__main__":
    sys.exit(main())
