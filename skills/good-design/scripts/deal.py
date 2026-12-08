#!/usr/bin/env python3
"""Deal a design direction from references/directions.json.

  python deal.py --prompt "game launcher for a fan patch" --tags launcher,game,dark --log .design/log.json
  python deal.py --list
  python deal.py --check          # contrast of every deck entry (exit 1 on failure)
  python deal.py --id ember       # take a named direction (a user-named tone)

Scoring: +2 per tag shared with the brief, +0 otherwise; directions used in the last 3 log
entries are skipped; ties are broken by a hash of the prompt so the same brief gives the same
deal but different briefs differ. The chosen direction is appended to the log.
"""
import argparse, hashlib, json, os, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.join(HERE, "..", "references", "directions.json")


def lum(hexcol):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


PAIRS = [("ink", "bg", 7.0), ("ink", "surface", 7.0), ("muted", "bg", 4.5),
         ("muted", "surface", 4.5), ("accent_ink", "accent", 4.5), ("accent", "bg", 3.0)]


def check(deck):
    bad = 0
    for d in deck:
        p = d["palette"]
        for fg, bg, need in PAIRS:
            c = contrast(p[fg], p[bg])
            if c < need:
                bad += 1
                print(f"FAIL {d['id']}: {fg} on {bg} = {c:.2f} (need {need})")
    print("deck ok" if not bad else f"{bad} contrast failure(s)")
    return bad


def tokens(d):
    p, f = d["palette"], d["fonts"]
    lines = [":root {"]
    for k, v in p.items():
        lines.append(f"  --{k.replace('_', '-')}: {v};")
    lines += [f"  --font-display: '{f['display']}', system-ui, sans-serif;",
              f"  --font-body: '{f['body']}', system-ui, sans-serif;",
              f"  --font-mono: '{f['mono']}', ui-monospace, monospace;",
              f"  --radius: {d['radius']}px;", "}"]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", default="")
    ap.add_argument("--tags", default="")
    ap.add_argument("--log", default="")
    ap.add_argument("--id", default="")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    deck = json.load(open(DECK, encoding="utf8"))["directions"]

    if a.check:
        sys.exit(1 if check(deck) else 0)
    if a.list:
        for d in deck:
            print(f"{d['id']:9} {d['tone']:42} tags: {', '.join(d['tags'])}")
        return
    if a.id:
        pick = next((d for d in deck if d["id"] == a.id), None)
        if not pick:
            sys.exit(f"no direction '{a.id}'. ids: " + ", ".join(d["id"] for d in deck))
    else:
        want = {t.strip().lower() for t in a.tags.split(",") if t.strip()}
        log = []
        if a.log and os.path.exists(a.log):
            log = json.load(open(a.log, encoding="utf8"))
        recent = {e["id"] for e in log[-3:]}
        seed = int(hashlib.sha256(a.prompt.encode()).hexdigest(), 16)
        ranked = sorted(
            (d for d in deck if d["id"] not in recent),
            key=lambda d: (-2 * len(want & set(d["tags"])), (seed ^ int(hashlib.sha256(d["id"].encode()).hexdigest(), 16)) % 1000))
        pick = ranked[0]
        print("runners-up:", ", ".join(d["id"] for d in ranked[1:3]))
    if a.log:
        os.makedirs(os.path.dirname(os.path.abspath(a.log)), exist_ok=True)
        log = json.load(open(a.log, encoding="utf8")) if os.path.exists(a.log) else []
        log.append({"id": pick["id"], "when": datetime.datetime.now().isoformat(timespec="seconds"), "prompt": a.prompt[:120]})
        json.dump(log, open(a.log, "w", encoding="utf8"), indent=1)
    print(f"direction: {pick['id']}  ({pick['name']}: {pick['tone']})")
    print(f"density: {pick['density']}   motion: {pick['motion']}")
    print(f"signature: {pick['signature']}")
    print(f"avoid: {pick['avoid']}\n")
    print(tokens(pick))


if __name__ == "__main__":
    main()
