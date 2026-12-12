#!/usr/bin/env python3
"""Two-source fact gate for any video channel.

Inputs (JSON):
  sources.json: {"S1": {"title", "publisher", "url", "tier": "primary|secondary|tertiary", "retrieved": "YYYY-MM-DD"}, ...}
  facts.json:   {"facts": [{"id", "text", "category": "fact|vendor_claim|attributed|inference|opinion",
                            "sources": ["S1", "S2"], "volatile": bool, "qualification": "",
                            "status": "verified|unverified|disputed", "hedge_in_narration": bool}]}

Rules (a failure exits 1):
  R1  every fact, vendor_claim or attributed claim cites at least two sources from two different publishers
  R2  every cited source id exists in sources.json
  R3  a volatile fact (price, count, ranking, date-sensitive state) has a non-empty qualification
  R4  a disputed fact has hedge_in_narration true
  R5  every inference or opinion is labelled as such (it must not cite itself as a fact)
  R6  a source retrieved more than 180 days before --as-of is flagged stale (warning only)

Usage: check_claims.py --sources sources.json --facts facts.json [--as-of YYYY-MM-DD] [--csv claims.csv]
"""
import argparse, csv, datetime, json, sys


def run(sources, facts_doc, as_of):
    fails, warns = [], []
    srcs = sources
    for f in facts_doc.get("facts", []):
        fid = f.get("id", "?")
        cat = f.get("category", "")
        cited = f.get("sources", [])
        if cat in ("fact", "vendor_claim", "attributed"):
            publishers = {srcs[s]["publisher"] for s in cited if s in srcs}
            if len(cited) < 2 or len(publishers) < 2:
                fails.append(f"R1 {fid}: needs two sources from two publishers (has {len(cited)} sources, {len(publishers)} publishers)")
        for s in cited:
            if s not in srcs:
                fails.append(f"R2 {fid}: unknown source id {s}")
            elif srcs[s].get("retrieved"):
                age = (as_of - datetime.date.fromisoformat(srcs[s]["retrieved"])).days
                if age > 180:
                    warns.append(f"R6 {fid}: source {s} retrieved {age} days before as-of date")
        if f.get("volatile") and not (f.get("qualification") or "").strip():
            fails.append(f"R3 {fid}: volatile fact has no qualification (conditions, date, geography)")
        if f.get("status") == "disputed" and not f.get("hedge_in_narration"):
            fails.append(f"R4 {fid}: disputed fact must be hedged in the narration")
        if cat in ("inference", "opinion") and f.get("status") == "verified":
            fails.append(f"R5 {fid}: {cat} must not be marked verified")
    return fails, warns


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", required=True)
    ap.add_argument("--facts", required=True)
    ap.add_argument("--as-of", default=datetime.date.today().isoformat())
    ap.add_argument("--csv")
    a = ap.parse_args(argv)
    try:
        sources = json.load(open(a.sources, encoding="utf8"))
        facts = json.load(open(a.facts, encoding="utf8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"bad input: {exc}", file=sys.stderr)
        return 2
    fails, warns = run(sources, facts, datetime.date.fromisoformat(a.as_of))
    for w in warns:
        print("WARN", w)
    for f in fails:
        print("FAIL", f)
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf8") as fh:
            w = csv.writer(fh)
            w.writerow(["id", "category", "status", "sources", "text"])
            for f in facts.get("facts", []):
                w.writerow([f.get("id"), f.get("category"), f.get("status"), ";".join(f.get("sources", [])), f.get("text")])
    print(f"{len(facts.get('facts', []))} facts checked: {len(fails)} fail, {len(warns)} warn")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
