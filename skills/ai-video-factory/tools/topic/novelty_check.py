#!/usr/bin/env python3
"""Topic novelty gate for any channel.

Reads topic-history.json (the channel's ledger) and a candidate topic, and returns
pass / warn / block with reasons. Standard library only.

Usage:
  novelty_check.py --history topic-history.json --candidate candidate.json [--json]

Exit code: 0 pass or warn, 1 block, 2 bad input.
"""
import argparse, datetime, json, sys

DEFAULTS = {
    "same_event_block": True,        # same event_key in any status -> block
    "shared_source_block": True,     # same source URL as an existing entry -> block
    "same_place_actor_days": 365,    # same place AND actor inside this window -> block
    "shared_attributes_days": 90,    # two of mechanism/era/place shared inside window -> warn
}
ATTRS = ("mechanism", "era", "place")


def _date(s):
    return datetime.date.fromisoformat(s)


def check(history, candidate, cfg=None):
    cfg = {**DEFAULTS, **(cfg or {})}
    today = datetime.date.fromisoformat(candidate.get("planned_date") or datetime.date.today().isoformat())
    reasons, verdict = [], "pass"
    entries = history.get("entries", [])
    excluded = {e.lower() for e in history.get("exclusions", [])}

    ek = (candidate.get("event_key") or "").strip().lower()
    if not ek:
        return {"verdict": "block", "reasons": ["candidate has no event_key"]}
    if ek in excluded:
        reasons.append(f"block: event_key '{ek}' is on the exclusion list (another channel's topic or a known duplicate)")
    for e in entries:
        if (e.get("event_key") or "").strip().lower() == ek and cfg["same_event_block"]:
            reasons.append(f"block: same event_key already in history ({e.get('slug')}, status {e.get('status')})")
        if candidate.get("source_urls") and e.get("source_urls"):
            shared = set(candidate["source_urls"]) & set(e["source_urls"])
            if shared and cfg["shared_source_block"]:
                reasons.append(f"block: shares source URL with {e.get('slug')}: {sorted(shared)[0]}")
        try:
            age = (today - _date(e["release_date"])).days if e.get("release_date") else None
        except ValueError:
            age = None
        recent = age is None or abs(age) <= cfg["same_place_actor_days"]
        if recent and candidate.get("place") and e.get("place") and candidate.get("actors") and e.get("actors"):
            if str(candidate["place"]).lower() == str(e["place"]).lower() and \
               set(map(str.lower, candidate["actors"])) & set(map(str.lower, e["actors"])):
                reasons.append(f"block: same place and actor as {e.get('slug')} within {cfg['same_place_actor_days']} days")
        window_ok = age is None or abs(age) <= cfg["shared_attributes_days"]
        if window_ok:
            shared = [a for a in ATTRS if candidate.get(a) and str(candidate.get(a)).lower() == str(e.get(a, "")).lower()]
            if len(shared) >= 2:
                reasons.append(f"warn: shares {', '.join(shared)} with {e.get('slug')} inside {cfg['shared_attributes_days']} days")

    if any(r.startswith("block") for r in reasons):
        verdict = "block"
    elif reasons:
        verdict = "warn"
    return {"verdict": verdict, "reasons": reasons, "event_key": ek}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--history", required=True)
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        history = json.load(open(a.history, encoding="utf8"))
        candidate = json.load(open(a.candidate, encoding="utf8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"bad input: {exc}", file=sys.stderr)
        return 2
    result = check(history, candidate)
    print(json.dumps(result, indent=2) if a.json else f"{result['verdict'].upper()}: " + "; ".join(result["reasons"] or ["no conflicts"]))
    return 1 if result["verdict"] == "block" else 0


if __name__ == "__main__":
    sys.exit(main())
