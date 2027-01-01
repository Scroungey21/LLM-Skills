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
  R7  cited sources have a publisher, public URL and valid retrieval date at or before --as-of
  R8  factual claims require verified or disputed status

Usage: check_claims.py --sources sources.json --facts facts.json [--as-of YYYY-MM-DD] [--csv claims.csv]
"""
import argparse, csv, datetime, json, re, sys
from urllib.parse import parse_qsl, urlsplit


def source_key(url):
    """Compare public destinations without share codes, fragments or tracking parameters."""
    if not isinstance(url, str) or re.search(r"[\s\\]", url):
        return None
    try:
        u = urlsplit(url)
        if u.scheme not in ("http", "https") or not u.hostname or u.username is not None:
            return None
        port = u.port
    except ValueError:
        return None
    host = u.hostname.lower().removeprefix("www.").rstrip(".")
    if not host:
        return None
    path = u.path.rstrip("/")
    args = parse_qsl(u.query, keep_blank_values=True)
    if host in {"youtube.com", "youtu.be", "m.youtube.com", "music.youtube.com", "youtube-nocookie.com"}:
        vid = path[1:] if host == "youtu.be" else ""
        if path == "/watch":
            vid = dict(args).get("v", "")
        elif path.startswith(("/shorts/", "/embed/", "/live/")):
            vid = path.split("/", 2)[2]
        if re.fullmatch(r"[a-zA-Z0-9_-]{11}", vid):
            return ("youtube", vid)
    params = sorted((k, v) for k, v in args
                    if not k.lower().startswith("utm_") and k.lower() not in {"fbclid", "gclid"})
    return (host, port if port not in (80, 443) else None, path, tuple(params))



def run(sources, facts_doc, as_of):
    fails, warns = [], []
    srcs = sources
    for f in facts_doc.get("facts", []):
        fid = f.get("id", "?")
        cat = f.get("category", "")
        cited = f.get("sources", [])
        if not isinstance(cited, list) or any(not isinstance(s, str) for s in cited):
            fails.append(f"R2 {fid}: sources must be a list of source IDs")
            continue
        publishers, links = set(), set()
        for source_id in dict.fromkeys(cited):
            source = srcs.get(source_id)
            if not isinstance(source, dict):
                fails.append(f"R2 {fid}: unknown source id {source_id}")
                continue
            pub = source.get("publisher")
            publisher = " ".join(pub.casefold().split()) if isinstance(pub, str) else ""
            key = source_key(source.get("url"))
            if not publisher or key is None:
                fails.append(f"R7 {fid}: {source_id} needs a publisher and valid HTTP(S) URL")
            else:
                publishers.add(publisher)
                links.add(key)
            try:
                retrieved = datetime.date.fromisoformat(source.get("retrieved", ""))
                if retrieved.isoformat() != source["retrieved"] or retrieved > as_of:
                    raise ValueError
            except (TypeError, ValueError):
                fails.append(f"R7 {fid}: {source_id} needs YYYY-MM-DD no later than {as_of}")
                continue
            age = (as_of - retrieved).days
            if age > 180:
                warns.append(f"R6 {fid}: source {source_id} retrieved {age} days before as-of date")
        if cat in ("fact", "vendor_claim", "attributed"):
            if len(publishers) < 2 or len(links) < 2:
                fails.append(f"R1 {fid}: needs two different URLs and publishers (has {len(links)} URLs, {len(publishers)} publishers)")
            if f.get("status") not in ("verified", "disputed"):
                fails.append(f"R8 {fid}: confirm the claim or keep it in the research notes")
        elif cat not in ("inference", "opinion"):
            fails.append(f"R8 {fid}: unknown claim category")
        if f.get("volatile") and not (f.get("qualification") or "").strip():
            fails.append(f"R3 {fid}: volatile fact has no qualification (conditions, date, geography)")
        if f.get("status") == "disputed" and f.get("hedge_in_narration") is not True:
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
        with open(a.sources, encoding="utf8") as handle:
            sources = json.load(handle)
        with open(a.facts, encoding="utf8") as handle:
            facts = json.load(handle)
        as_of = datetime.date.fromisoformat(a.as_of)
        if (not isinstance(sources, dict) or not isinstance(facts, dict)
                or not isinstance(facts.get("facts"), list)
                or not all(isinstance(fact, dict) for fact in facts["facts"])):
            raise ValueError("expected a source object and a facts array of objects")
    except (OSError, ValueError) as exc:
        print(f"bad input: {exc}", file=sys.stderr)
        return 2
    fails, warns = run(sources, facts, as_of)
    for w in warns:
        print("WARN", w)
    for f in fails:
        print("FAIL", f)
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf8") as fh:
            w = csv.writer(fh)
            w.writerow(["id", "category", "status", "sources", "text"])
            for f in facts.get("facts", []):
                cited = f.get("sources", [])
                labels = ";".join(map(str, cited)) if isinstance(cited, list) else ""
                w.writerow([f.get("id"), f.get("category"), f.get("status"), labels, f.get("text")])
    print(f"{len(facts.get('facts', []))} facts checked: {len(fails)} fail, {len(warns)} warn")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
