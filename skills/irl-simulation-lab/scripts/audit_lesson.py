#!/usr/bin/env python3
"""Audit an IRON/MOTION lesson HTML against the acceptance check.

Usage:
  python3 -I audit_lesson.py LESSON.html [--three-dir DIR] [--shots DIR]

--three-dir  Folder holding a local `node_modules/three` (npm i three@0.128.0).
             Needed when the sandbox cannot reach cdn.jsdelivr.net. CDN requests
             for three.js files are answered from this folder.
--shots      Save one screenshot per step and tab.

The lesson must follow the engine contract in references/engine-map.md:
ids #crumb #next #progressLine #mission #dock #ins #body #refcard,
globals GLOSSARY and PATHS, class names .term .tab .node.

Exit code 0 = no FAIL. WARN lines need a human decision.
"""
import argparse, os, re, sys, pathlib
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("html")
ap.add_argument("--three-dir")
ap.add_argument("--shots")
a = ap.parse_args()

src = pathlib.Path(a.html).read_text(encoding="utf-8")
rows = []  # (level, message)
def add(level, msg): rows.append((level, msg))

# ---- static checks ---------------------------------------------------------
# code constructs only; prose that mentions or denies particles is fine
for pat in [r"new\s+THREE\.Points\b", r"new\s+THREE\.Sprite\b", r"new\s+THREE\.Particle", r"ParticleSystem\s*\(", r"confetti\s*\(", r"canvas-confetti"]:
    m = re.search(pat, src, re.I)
    if m:
        add("FAIL", f"decorative particle/confetti construct at line {src[:m.start()].count(chr(10))+1}: {m.group(0)}")

for bad in [r"\blol\b", r"\bomg\b", r"\bsassy\b", r"🎉|🔥|😂|🚀"]:
    m = re.search(bad, src, re.I)
    if m:
        add("WARN", f"tone: found '{m.group(0)}' at line {src[:m.start()].count(chr(10))+1}")

# ---- browser run -----------------------------------------------------------
three_routes = {}
if a.three_dir:
    base = pathlib.Path(a.three_dir) / "node_modules" / "three"
    three_routes = {
        "three@0.128.0/build/three.min.js": base / "build/three.min.js",
        "three@0.128.0/examples/js/controls/OrbitControls.js": base / "examples/js/controls/OrbitControls.js",
        "three@0.128.0/examples/js/renderers/CSS2DRenderer.js": base / "examples/js/renderers/CSS2DRenderer.js",
    }

errors = []
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    pg.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)

    def route(r):
        url = r.request.url
        for k, f in three_routes.items():
            if url.endswith(k) and f.exists():
                return r.fulfill(path=str(f), content_type="application/javascript")
        if url.startswith("file://") or url.startswith("data:"):
            return r.continue_()
        if three_routes and "cdn.jsdelivr.net" in url:
            return r.abort()
        r.continue_()
    pg.route("**/*", route)
    pg.goto(pathlib.Path(a.html).resolve().as_uri())
    pg.wait_for_timeout(1200)

    ids = ["crumb", "next", "progressLine", "mission", "dock", "ins", "body", "refcard"]
    missing = [i for i in ids if not pg.query_selector("#" + i)]
    if missing:
        add("FAIL", f"engine-contract ids missing: {missing}")

    have = pg.evaluate("typeof GLOSSARY !== 'undefined' && typeof PATHS !== 'undefined'")
    if not have:
        add("FAIL", "globals GLOSSARY / PATHS not found; cannot audit content")
    else:
        # glossary integrity
        bad = pg.evaluate("""() => {
          const need=['title','kind','summary','useful','lab','refs','see','detail'];
          const out=[], keys=Object.keys(GLOSSARY);
          for(const k of keys){const e=GLOSSARY[k];
            for(const f of need) if(e[f]===undefined||e[f]===''||(Array.isArray(e[f])&&!e[f].length&&f==='refs')) out.push(k+': missing '+f);
            for(const s of (e.see||[])) if(!GLOSSARY[s]) out.push(k+': dangling related term '+s);
          } return {n:keys.length,bad:out};}""")
        add("PASS" if not bad["bad"] else "FAIL", f"glossary: {bad['n']} entries, {len(bad['bad'])} problems")
        for x in bad["bad"][:15]: add("FAIL", "  " + x)

        # path integrity
        pr = pg.evaluate("""() => {
          const out=[]; const paths=Object.keys(PATHS);
          for(const pk of paths) PATHS[pk].forEach((s,i)=>{
            const t=`${pk}[${i+1}]`;
            for(const f of ['title','short','device','focusPort','rxPort','rxMsg','txPort','txMsg','layer','summary','why','refs','fidelity','check'])
              if(!s[f]) out.push(t+': missing '+f);
            if(s.fidelity){const k=s.fidelity.map(x=>x[0]);
              if(!k.includes('REAL')) out.push(t+': no REAL fidelity line');
              if(!k.includes('SIM')) out.push(t+': no SIM fidelity line (what is simplified?)');}
            if(s.check&&(s.check.options||[]).length!==2) out.push(t+': check needs exactly 2 options');
          });
          return {paths,out};}""")
        add("PASS" if not pr["out"] else "FAIL", f"paths {pr['paths']}: {len(pr['out'])} problems")
        for x in pr["out"][:15]: add("FAIL", "  " + x)
        if not any(k.lower().startswith("fail") for k in pr["paths"]):
            add("FAIL", "no failure path: the failure case must be shown, not described")

        # walk every step x tab, collect untermed technical tokens and run POE check
        n_steps = pg.evaluate("currentPath().length")
        tabs = pg.eval_on_selector_all(".tab", "els=>els.map(e=>e.dataset.t)")
        untermed, dangling, nexts = {}, set(), set()
        TOK = re.compile(r"0x[0-9A-Fa-f]+|\b[A-Za-z][A-Za-z0-9]*(?:[/\-.:][A-Za-z0-9]+)+\b|\b[A-Z]{2,}[A-Za-z0-9+]*\b|\b[a-z]+\d+[a-z0-9]*\b")
        SAFE = set("OK OR AND NOT THE A B REAL SIM ANALOGY HOP PATH NEXT PREV PLAY QUIET OVERVIEW REPLAY ON OFF HIGH LOW".split())
        for si in range(n_steps):
            pg.keyboard.press(str(si + 1)); pg.wait_for_timeout(120)
            nxt = pg.inner_text("#next").strip()
            nexts.add(nxt)
            if not nxt: add("FAIL", f"step {si+1}: #next is empty (need exactly one next action)")
            if si == 0 and a.shots: os.makedirs(a.shots, exist_ok=True)
            for t in tabs:
                pg.click(f'.tab[data-t="{t}"]'); pg.wait_for_timeout(80)
                if a.shots: pg.screenshot(path=f"{a.shots}/step{si+1}_{t}.png")
                if t == "glossary": continue
                res = pg.evaluate("""() => {
                  const roots=['#guideText','#crumb','#next','#progressLine','#ins-t','#ins-s','#body','#mission'].map(s=>document.querySelector(s)).filter(Boolean);
                  const txt=[], dang=[];
                  for(const r of roots){
                    const w=document.createTreeWalker(r,NodeFilter.SHOW_TEXT);
                    while(w.nextNode()){const n=w.currentNode; if(!n.nodeValue.trim()) continue;
                      if(n.parentElement.closest('.term,.chip,button,.port,.tab,.node,canvas')) continue; txt.push(n.nodeValue);}
                    r.querySelectorAll('.term').forEach(e=>{if(!GLOSSARY[e.dataset.g]) dang.push(e.dataset.g)});
                  } return {txt,dang};}""")
                for s in res["txt"]:
                    for m in TOK.findall(s):
                        if m in SAFE or m.isdigit(): continue
                        if re.fullmatch(r"[0-9a-fA-F]{2}", m): continue          # hex byte in a dump row
                        if re.fullmatch(r"[A-Za-z]+(?:-[A-Za-z]+)+", m) and not re.search(r"[A-Z].*[A-Z]", m): continue  # plain hyphenated English
                        untermed.setdefault(m, f"step {si+1}/{t}")
                dangling.update(res["dang"])
        if dangling: add("FAIL", f"terms wrapped but missing from GLOSSARY: {sorted(dangling)[:20]}")
        if untermed:
            add("WARN", f"{len(untermed)} technical-looking tokens are not hoverable (first 40):")
            for k, v in list(untermed.items())[:40]: add("WARN", f"  {k!r}  first seen {v}")
        else:
            add("PASS", "every technical-looking token in the UI is a hoverable term")

        # hover + pin behaviour
        pg.keyboard.press("1"); pg.click('.tab[data-t="summary"]'); pg.wait_for_timeout(150)
        t0 = pg.query_selector("#body .term")
        if t0:
            t0.hover(); pg.wait_for_timeout(350)
            card = pg.inner_text("#refcard") if pg.is_visible("#refcard") else ""
            need = ["Summary", "What it is useful for", "In this lab", "Need to know", "References", "Related terms"]
            miss = [x for x in need if x.lower() not in card.lower()]
            add("PASS" if not miss else "FAIL", "hover card shows all six reference sections" if not miss else f"hover card missing sections: {miss}")
            t0.click(); pg.wait_for_timeout(150)
            add("PASS" if pg.evaluate("document.getElementById('refcard').classList.contains('pinned')") else "FAIL", "click pins the reference card")
            pg.keyboard.press("Escape"); pg.wait_for_timeout(100)
            add("PASS" if not pg.is_visible("#refcard") else "FAIL", "Esc closes the pinned card")
        else:
            add("FAIL", "no .term found in #body to test hover")

        # re-entry: quiet toggle, overview, replay must not throw
        for k in ["q", "q", "r"]: pg.keyboard.press(k); pg.wait_for_timeout(80)
        pg.click("#overview"); pg.wait_for_timeout(300)
        add("PASS", "quiet / overview / replay controls ran")
    b.close()

if errors:
    for e in sorted(set(errors))[:20]: add("FAIL", "runtime: " + e)
else:
    add("PASS", "no console or page errors")

order = {"FAIL": 0, "WARN": 1, "PASS": 2}
for lvl, msg in rows: print(f"[{lvl}] {msg}")
fails = sum(1 for l, _ in rows if l == "FAIL"); warns = sum(1 for l, _ in rows if l == "WARN")
print(f"\n{fails} FAIL, {warns} WARN")
print("Manual items the script cannot judge: numbers traceable to spec, physical substrate shown, re-entry in <3 s, tone.")
sys.exit(1 if fails else 0)
