#!/usr/bin/env python3
"""Static floor checks for a single HTML file (inline <style> and <script>) or a CSS file.

  python lint.py page.html [--css extra.css ...]

FAIL = breaks the floor in references/floor.md (exit code 1).  WARN = look at it.
Interactive checks (from the concept-GUI standard): every id the script reads exists, every
inline handler (onclick="f()") is defined, inline scripts pass `node --check` when node exists.
"""
import re, sys, os, subprocess, tempfile, colorsys

fails, warns = [], []
def FAIL(m): fails.append(m)
def WARN(m): warns.append(m)


def strip_root_blocks(css):
    """Remove :root / [data-theme] / @media-query-less token blocks so literal colours there are allowed."""
    out, i = [], 0
    pat = re.compile(r"(:root|\[data-[\w-]+[^\]]*\]|html\[data-[^\]]*\])\s*\{")
    while True:
        m = pat.search(css, i)
        if not m:
            out.append(css[i:]); break
        out.append(css[i:m.start()])
        depth, j = 1, m.end()
        while j < len(css) and depth:
            depth += {"{": 1, "}": -1}.get(css[j], 0); j += 1
        i = j
    return "".join(out)


def hue_of(hexcol):
    h = hexcol.lstrip("#")
    if len(h) == 3: h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hh, s, v = colorsys.rgb_to_hsv(r, g, b)
    return hh * 360, s, v


def check_css(css, html):
    nocomment = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    outside = strip_root_blocks(nocomment)
    lits = re.findall(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)", outside)
    lits = [l for l in lits if not re.fullmatch(r"#(fff|000|ffffff|000000)", l, re.I) and not l.lower().startswith(("rgba(0,0,0", "rgba(0, 0, 0", "rgba(255,255,255", "rgba(255, 255, 255"))]
    if lits:
        FAIL(f"{len(lits)} literal colour(s) outside the token block, e.g. {lits[0]} (route every colour through a :root token)")
    outside = re.sub(r"@font-face\s*\{[^}]*\}", "", outside)   # declaring a face is not using one
    fam = re.findall(r"font-family\s*:\s*([^;}]+)", outside)
    fam = [f for f in fam if "var(" not in f]
    if fam:
        FAIL(f"{len(fam)} font-family outside the token block, e.g. {fam[0].strip()[:40]}")
    if re.search(r"transition\s*:\s*all\b|transition-property\s*:\s*all\b", nocomment):
        FAIL("transition: all")
    for m in re.finditer(r"transition(?:-property)?\s*:\s*([^;}]+)", nocomment):
        if re.search(r"\b(width|height|top|left|right|bottom|margin[\w-]*|padding[\w-]*)\b", m.group(1)):
            FAIL(f"transition on a layout property: {m.group(1).strip()[:50]}"); break
    for m in re.finditer(r"@keyframes\s+[\w-]+\s*\{", nocomment):
        depth, j = 1, m.end()
        while j < len(nocomment) and depth:
            depth += {"{": 1, "}": -1}.get(nocomment[j], 0); j += 1
        if re.search(r"\b(width|height|top|left|margin[\w-]*)\s*:", nocomment[m.end():j]):
            FAIL("a @keyframes animates a layout property (use transform/opacity)"); break
    if re.search(r"overflow-x\s*:\s*hidden|(?<![\w-])width\s*:\s*100vw", nocomment):
        FAIL("overflow-x: hidden or width: 100vw (fix the layout, use overflow-x: clip)")
    elif "100vw" in nocomment:
        WARN("100vw used (it includes the scrollbar; prefer 100% or dvw where it can overflow)")
    uses_motion = re.search(r"transition\s*:|animation\s*:|@keyframes", nocomment)
    if uses_motion and "prefers-reduced-motion" not in nocomment:
        FAIL("motion without a prefers-reduced-motion fallback")
    if re.search(r"<(a|button|input|select|textarea)\b|tabindex", html or "", re.I) and ":focus-visible" not in nocomment:
        FAIL("interactive elements but no :focus-visible style")
    if re.search(r"outline\s*:\s*(none|0)\b", nocomment) and ":focus-visible" not in nocomment:
        FAIL("outline removed with no :focus-visible replacement")
    for m in re.finditer(r"[^{}]*\{[^}]*\}", nocomment):
        b = m.group(0)
        if re.search(r"text-transform\s*:\s*uppercase", b) and re.search(r"letter-spacing\s*:\s*0?\.(0[5-9]|[1-9])", b):
            WARN("tracked capitals label (eyebrow style): " + b.split("{")[0].strip()[:40]); break
    for g in re.findall(r"gradient\([^;}]*", nocomment):
        hues = [hue_of(h) for h in re.findall(r"#[0-9a-fA-F]{6}\b", g)]
        if any(250 <= h <= 300 and s > 0.35 for h, s, v in hues):
            WARN("gradient with a purple/violet stop"); break
    if len(re.findall(r"@font-face|fonts\.googleapis", css + (html or ""))) == 0 and fam == [] and "--font" not in css:
        WARN("no font tokens found")


def check_html(html):
    if not re.search(r"<html[^>]*\blang=", html, re.I): WARN("<html> has no lang")
    if not re.search(r'name=["\']viewport', html, re.I): WARN("no viewport meta")
    if not re.search(r"<title>.+?</title>", html, re.I | re.S): WARN("no <title>")
    for img in re.findall(r"<img\b[^>]*>", html, re.I):
        if not re.search(r"\balt=", img, re.I): FAIL("an <img> has no alt: " + img[:60]); break
    for b in re.findall(r"<button\b[^>]*>(.*?)</button>", html, re.I | re.S):
        txt = re.sub(r"<[^>]+>", "", b).strip()
        if not txt and "aria-label" not in b: WARN("a <button> with no text and no aria-label"); break
    emoji = re.findall(r"[\U0001F300-\U0001FAFF☀-➿]", re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S))
    if emoji: WARN(f"{len(emoji)} emoji in the markup (not as icons)")
    if re.search(r"<(table|div)[^>]*(window|browser)-?(chrome|frame)", html, re.I): WARN("hand-drawn window chrome?")
    if re.search(r"(<noscript>|class=\"[^\"]*\breveal\b)", html) is None and re.search(r"opacity\s*:\s*0\b[^}]*}", html) and "<script" not in html:
        WARN("opacity:0 content with no script to reveal it")


def check_interactive(html):
    ids = set(re.findall(r"\bid=[\"']([\w:-]+)[\"']", html))
    scripts = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, re.S | re.I)
    js = "\n".join(scripts)
    if not js.strip(): return
    for rid in set(re.findall(r"getElementById\(\s*[\"']([\w:-]+)[\"']", js)) | set(re.findall(r"querySelector\(\s*[\"']#([\w:-]+)[\"']\s*\)", js)):
        if rid not in ids: FAIL(f"script reads #{rid} but no element has that id")
    defined = set(re.findall(r"function\s+([A-Za-z_$][\w$]*)", js)) | set(re.findall(r"(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:function|\()", js)) | set(re.findall(r"window\.([A-Za-z_$][\w$]*)\s*=", js))
    for h in set(re.findall(r"\bon(?:click|change|input|submit|keydown)=[\"']\s*([A-Za-z_$][\w$]*)\s*\(", html)):
        if h not in defined and h not in {"alert", "confirm", "event"}: FAIL(f"inline handler {h}() is not defined in the page scripts")
    node = None
    for cand in ("node", "node.exe"):
        try:
            subprocess.run([cand, "--version"], capture_output=True, check=True); node = cand; break
        except Exception: pass
    if node:
        for n, s in enumerate(scripts):
            if re.search(r"type=[\"']module", "", re.I): pass
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf8") as t:
                t.write(s); p = t.name
            r = subprocess.run([node, "--check", p], capture_output=True, text=True)
            os.unlink(p)
            if r.returncode: FAIL(f"inline script {n + 1} has a syntax error: " + next((l for l in r.stderr.splitlines() if "Error" in l), "?")[:100])
    else:
        WARN("node not found: inline scripts were not syntax-checked")


def main():
    args = sys.argv[1:]
    if not args: sys.exit(__doc__)
    extra = []
    while "--css" in args:
        i = args.index("--css"); extra.append(args[i + 1]); del args[i:i + 2]
    path = args[0]
    src = open(path, encoding="utf8", errors="replace").read()
    css = src
    html = None
    if path.lower().endswith((".html", ".htm")):
        html = src
        css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", src, re.S | re.I))
        css += "\n".join(re.findall(r"style=\"([^\"]*)\"", src))
        check_html(src)
        check_interactive(src)
    for e in extra: css += "\n" + open(e, encoding="utf8", errors="replace").read()
    check_css(css, html)
    for m in fails: print("FAIL ", m)
    for m in warns: print("WARN ", m)
    print(f"{len(fails)} fail, {len(warns)} warn")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
