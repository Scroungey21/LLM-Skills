"""Render a TP written in Markdown to one self-contained, offline HTML page (template D).

usage:
  build   python md2html.py TP01.md OUT.html [--seed seed.js] [--checks checks.json]
                            [--deny deny.txt] [--hints-label REGEX] [--link-images]
  check   python md2html.py --check OUT.html [--deny deny.txt] [--source TP01.md]
  hash    python md2html.py --hash-check ID VALUE [--tol T [--width W]]
  seed    python md2html.py --test-seed seed.js --ref "<command>" | module.py:function
                            --keys keys.txt [--node PATH]
needs:  pip install markdown   (node >= 18 only for --test-seed)

Exit codes (VERIFY-14): 0 PASS, 1 FAIL, 2 ENV ERROR or usage.

The Markdown is the source and is only read: this script writes one .html file and
never writes Markdown. Code blocks keep their exact text (tabs included); a browser
scrolls long lines instead of wrapping them (CORR-11).

Conventions read from the sheet (template D in references/tp-template.md):
- Hints: a paragraph that starts with "Hints" and says "increasing strength" (bold or
  not), directly followed by a numbered list. Each item becomes a closed <details>
  "Hint n". --hints-label REGEX replaces the default pattern (another language).
- Closing sections: headings that start with "Prediction answers", "Check yourself" or
  "Answers to the entry check" get their content folded in a closed <details>.
- Self-checks come from --checks (a JSON file of hashes, never plain values; build its
  entries with --hash-check). Each entry is placed at the end of the section whose
  heading starts with its "after" text.
- Seed: --seed names the series' classic-script module that defines tplabSeed(key);
  it is inlined into the page.

The build refuses an input or a checks file under an "answers" folder, refuses to
write over its input, and runs --check on the page it wrote (with --deny if given).
"""
import base64
import hashlib
import html
import json
import math
import mimetypes
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from html.parser import HTMLParser

PASS, FAIL, ENV = 0, 1, 2
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_HINTS = r"^\s*(?:<strong>)?\s*hints?\b[^<]*?(?:</strong>)?[^<]*increasing strength"
COLLAPSE = ("Prediction answers", "Check yourself", "Answers to the entry check")
EXTENSIONS = ["tables", "fenced_code", "sane_lists", "attr_list", "md_in_html", "toc"]
TAB = ""  # tabs inside code survive python-markdown's tab expansion through this placeholder


class UsageError(Exception):
    pass


# ---------------------------------------------------------------- normalisation (mirrored in RUNTIME_JS)

NUM_RE = re.compile(r"[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")
DEC_RE = re.compile(r"([+-]?)([0-9]*)(?:\.([0-9]*))?")


def norm_exact(value):
    """Text: NFC, trimmed, lower case, inner spaces collapsed. Plain decimals: canonical form ("3.0" -> "3")."""
    s = unicodedata.normalize("NFC", str(value))
    s = re.sub(r"[ \t\r\n\f\v]+", " ", s).strip(" ").lower()
    m = DEC_RE.fullmatch(s)
    if m and re.search(r"[0-9]", s):
        sign, whole, frac = m.group(1), m.group(2).lstrip("0") or "0", (m.group(3) or "").rstrip("0")
        s = whole + ("." + frac if frac else "")
        if sign == "-" and s != "0":
            s = "-" + s
    return s


def parse_number(value):
    s = str(value).strip().replace(" ", "")
    if "," in s and "." not in s:
        s = s.replace(",", ".")  # decimal comma
    if not NUM_RE.fullmatch(s):
        return None
    x = float(s)
    return x if math.isfinite(x) else None


def digest(salt, check_id, payload):
    return hashlib.sha256(("%s|%s|%s" % (salt, check_id, payload)).encode("utf-8")).hexdigest()


def hash_entry(check_id, value, tol=None, width=None):
    salt = secrets.token_hex(16)
    if tol is None:
        return {"id": check_id, "kind": "exact", "salt": salt, "sha256": [digest(salt, check_id, norm_exact(value))]}
    x = parse_number(value)
    if x is None or tol <= 0:
        raise UsageError("a band check needs a number and a tolerance > 0")
    width = width or tol / 2
    lo, hi = math.floor((x - tol) / width), math.floor((x + tol) / width)
    hashes = sorted(digest(salt, check_id, str(i)) for i in range(lo, hi + 1))
    return {"id": check_id, "kind": "band", "width": width, "salt": salt, "sha256": hashes}


# ---------------------------------------------------------------- the page's own script

RUNTIME_JS = r"""
var TPLAB = (function () {
  "use strict";
  var K = [0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
    0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
    0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
    0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
    0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
    0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
    0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
  function utf8(str) { return new TextEncoder().encode(str); }
  function hex(bytes) { var s = ""; for (var i = 0; i < bytes.length; i++) s += (bytes[i] + 256).toString(16).slice(1); return s; }
  // Pure-JS SHA-256: used when crypto.subtle is missing (some file:// contexts, old browsers).
  function sha256Fallback(str) {
    var m = utf8(str), l = m.length, n = ((l + 9 + 63) >> 6) << 6, b = new Uint8Array(n);
    b.set(m); b[l] = 0x80;
    var bits = l * 8; for (var i = 0; i < 8; i++) { b[n - 1 - i] = bits & 0xff; bits = Math.floor(bits / 256); }
    var h = [0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];
    var w = new Array(64);
    function r(x, c) { return (x >>> c) | (x << (32 - c)); }
    for (var o = 0; o < n; o += 64) {
      for (var t = 0; t < 16; t++) w[t] = (b[o+4*t] << 24) | (b[o+4*t+1] << 16) | (b[o+4*t+2] << 8) | b[o+4*t+3];
      for (t = 16; t < 64; t++) {
        var s0 = r(w[t-15], 7) ^ r(w[t-15], 18) ^ (w[t-15] >>> 3), s1 = r(w[t-2], 17) ^ r(w[t-2], 19) ^ (w[t-2] >>> 10);
        w[t] = (w[t-16] + s0 + w[t-7] + s1) | 0;
      }
      var a = h[0], c1 = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], k = h[7];
      for (t = 0; t < 64; t++) {
        var S1 = r(e, 6) ^ r(e, 11) ^ r(e, 25), ch = (e & f) ^ (~e & g), t1 = (k + S1 + ch + K[t] + w[t]) | 0;
        var S0 = r(a, 2) ^ r(a, 13) ^ r(a, 22), mj = (a & c1) ^ (a & c) ^ (c1 & c), t2 = (S0 + mj) | 0;
        k = g; g = f; f = e; e = (d + t1) | 0; d = c; c = c1; c1 = a; a = (t1 + t2) | 0;
      }
      h[0] = (h[0] + a) | 0; h[1] = (h[1] + c1) | 0; h[2] = (h[2] + c) | 0; h[3] = (h[3] + d) | 0;
      h[4] = (h[4] + e) | 0; h[5] = (h[5] + f) | 0; h[6] = (h[6] + g) | 0; h[7] = (h[7] + k) | 0;
    }
    var out = new Uint8Array(32);
    for (i = 0; i < 8; i++) { out[4*i] = h[i] >>> 24; out[4*i+1] = (h[i] >>> 16) & 255; out[4*i+2] = (h[i] >>> 8) & 255; out[4*i+3] = h[i] & 255; }
    return hex(out);
  }
  function sha256(str) {
    try {
      if (typeof crypto !== "undefined" && crypto.subtle && crypto.subtle.digest) {
        return crypto.subtle.digest("SHA-256", utf8(str)).then(function (buf) { return hex(new Uint8Array(buf)); },
                                                                function () { return sha256Fallback(str); });
      }
    } catch (err) { /* fall through */ }
    return Promise.resolve(sha256Fallback(str));
  }
  // Must stay identical to norm_exact() and parse_number() in md2html.py.
  function normExact(value) {
    var s = String(value).normalize("NFC").replace(/[ \t\r\n\f\v]+/g, " ").replace(/^ +| +$/g, "").toLowerCase();
    var m = /^([+-]?)([0-9]*)(?:\.([0-9]*))?$/.exec(s);
    if (m && /[0-9]/.test(s)) {
      var whole = m[2].replace(/^0+/, "") || "0", frac = (m[3] || "").replace(/0+$/, "");
      s = whole + (frac ? "." + frac : "");
      if (m[1] === "-" && s !== "0") s = "-" + s;
    }
    return s;
  }
  function parseNumber(value) {
    var s = String(value).trim().replace(/ /g, "");
    if (s.indexOf(",") >= 0 && s.indexOf(".") < 0) s = s.replace(/,/g, ".");
    if (!/^[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?$/.test(s)) return null;
    var x = Number(s);
    return isFinite(x) ? x : null;
  }
  function payload(kind, width, value) {
    if (kind === "band") { var x = parseNumber(value); return x === null ? null : String(Math.floor(x / width)); }
    return normExact(value);
  }
  function check(spec, value) {
    var p = payload(spec.kind, spec.width, value);
    if (p === null) return Promise.resolve("notnumber");
    return sha256(spec.salt + "|" + spec.id + "|" + p).then(function (d) { return spec.sha256.indexOf(d) >= 0 ? "match" : "nomatch"; });
  }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; }
  function show(v) { return (typeof v === "object" && v !== null) ? JSON.stringify(v) : String(v); }
  function seedPanel() {
    var box = document.getElementById("tplab-seed"); if (!box) return;
    var input = box.querySelector("input"), out = box.querySelector(".tplab-params"), examples = [];
    var exampleKeys = (typeof TPLAB_EXAMPLE_KEYS !== "undefined") ? TPLAB_EXAMPLE_KEYS : [];
    for (var x = 0; x < exampleKeys.length; x++) {
      try { examples.push(JSON.stringify(tplabSeed(exampleKeys[x]))); } catch (err) { /* ignore a bad example */ }
    }
    function update() {
      var key = input.value, res;
      try { localStorage.setItem("tplab-key", key); } catch (err) { /* storage is optional */ }
      out.textContent = "";
      if (key === "") { out.appendChild(el("p", "tplab-note", "Type your key to see your parameters.")); return; }
      try { res = tplabSeed(key); } catch (err) { res = { error: String(err && err.message || err) }; }
      if (!res || typeof res !== "object") res = { error: "tplabSeed returned no object" };
      if (res.error !== undefined) { out.appendChild(el("p", "tplab-bad", "Key refused: " + res.error)); return; }
      // an example key is recognised by its result, so "Ada!" or " A D A " are caught as well as "ada"
      if (examples.indexOf(JSON.stringify(res)) >= 0) out.appendChild(el("p", "tplab-bad", "Example key, not your hand-in: use your own key."));
      var table = el("table"), names = Object.keys(res);
      for (var i = 0; i < names.length; i++) {
        var tr = el("tr"); tr.appendChild(el("th", null, names[i])); tr.appendChild(el("td", null, show(res[names[i]]))); table.appendChild(tr);
      }
      out.appendChild(table);
    }
    try { var saved = localStorage.getItem("tplab-key"); if (saved) input.value = saved; } catch (err) { /* optional */ }
    input.addEventListener("input", update); update();
  }
  function selfChecks() {
    var boxes = document.querySelectorAll(".tplab-selfcheck");
    Array.prototype.forEach.call(boxes, function (box) {
      var spec = JSON.parse(box.getAttribute("data-spec")), input = box.querySelector("input"), out = box.querySelector(".tplab-result");
      function run() {
        check(spec, input.value).then(function (r) {
          out.className = "tplab-result " + (r === "match" ? "tplab-good" : "tplab-bad");
          out.textContent = r === "match" ? "matches" : (r === "notnumber" ? "enter a number" : "does not match: look again at your run");
        });
      }
      box.querySelector("button").addEventListener("click", run);
      input.addEventListener("keydown", function (ev) { if (ev.key === "Enter") run(); });
    });
  }
  if (typeof document !== "undefined") {
    document.addEventListener("DOMContentLoaded", function () { seedPanel(); selfChecks(); });
  }
  return { sha256: sha256, sha256Fallback: sha256Fallback, normExact: normExact, parseNumber: parseNumber, payload: payload, check: check };
})();
"""

CSS = """
:root { --bg: #ffffff; --fg: #1b1b1b; --muted: #5a5a5a; --line: #c8c8c8; --code: #f3f3f3;
        --quote: #f6f6f6; --good: #1d6b2f; --bad: #a32020; --accent: #2a5db0; }
@media (prefers-color-scheme: dark) {
  :root { --bg: #161616; --fg: #e6e6e6; --muted: #a8a8a8; --line: #444; --code: #232323;
          --quote: #1e1e1e; --good: #6fcf86; --bad: #ff8a8a; --accent: #8ab4ff; } }
html { background: var(--bg); }
body { background: var(--bg); color: var(--fg); font: 16px/1.5 system-ui, sans-serif;
       max-width: 52rem; margin: 0 auto; padding: 1rem; overflow-wrap: break-word; }
h1 { font-size: 1.7rem; } h2 { border-bottom: 1px solid var(--line); margin-top: 2rem; }
a { color: var(--accent); }
code { font-family: ui-monospace, Consolas, monospace; background: var(--code); padding: 0 .2em; }
pre { background: var(--code); border: 1px solid var(--line); padding: .6rem; overflow-x: auto; tab-size: 4; }
pre code { padding: 0; white-space: pre; }
.tplab-table { overflow-x: auto; } table { border-collapse: collapse; margin: .5rem 0; }
th, td { border: 1px solid var(--line); padding: .25rem .5rem; vertical-align: top; text-align: left; }
blockquote { border-left: 4px solid var(--muted); margin: .8rem 0; padding: .1rem .8rem; background: var(--quote); }
img { max-width: 100%; height: auto; }
details { border: 1px solid var(--line); border-radius: 4px; padding: .3rem .6rem; margin: .4rem 0; }
summary { cursor: pointer; font-weight: 600; }
.tplab-box { border: 2px solid var(--accent); border-radius: 6px; padding: .5rem .8rem; margin: 1rem 0; }
.tplab-selfcheck input, .tplab-box input { font: inherit; padding: .2rem .4rem; max-width: 100%; }
.tplab-good { color: var(--good); font-weight: 600; } .tplab-bad { color: var(--bad); font-weight: 600; }
.tplab-note { color: var(--muted); }
"""


# ---------------------------------------------------------------- build

def load_markdown():
    try:
        import markdown
    except ImportError:
        raise EnvironmentError("the Python package 'markdown' is missing: pip install markdown")
    sys.dont_write_bytecode = True  # do not leave a new __pycache__ beside md2pdf.py
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    from md2pdf import prepare
    return markdown, prepare


def protect_tabs(text):
    """Swap tabs inside fenced code for a placeholder, so python-markdown does not expand them."""
    out, fence = [], None
    for line in text.split("\n"):
        body = line.lstrip(">").lstrip(" ") if line.startswith(">") else line.lstrip()
        if fence is None and body.startswith(("```", "~~~")):
            fence = body[:3]
        elif fence is not None and body.startswith(fence) and body.strip("`~ ") == "":
            fence = None
        elif fence is not None:
            line = line.replace("\t", TAB)
        out.append(line)
    return "\n".join(out)


def under_answers(path):
    parts = re.split(r"[\\/]+", os.path.abspath(path).lower())
    return "answers" in parts


def embed_images(page, base, link_only):
    def repl(m):
        src = html.unescape(m.group(2))
        if re.match(r"^(?:[a-z][a-z0-9+.-]*:|//)", src, re.I):
            return m.group(0)  # data: stays; anything remote is reported by --check
        path = os.path.normpath(os.path.join(base, src))
        if not os.path.isfile(path):
            raise ValueError("image not found: %s" % path)
        if link_only:
            return m.group(0)
        mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
        data = base64.b64encode(open(path, "rb").read()).decode("ascii")
        return '%ssrc="data:%s;base64,%s"' % (m.group(1), mime, data)
    return re.sub(r'(<img\b[^>]*?\s)src="([^"]*)"', repl, page)


def balanced_end(page, start, tag):
    """Index just after the </tag> that closes the <tag ...> opening at `start`."""
    depth, pos = 0, start
    pat = re.compile(r"<(/?)%s\b[^>]*>" % tag, re.I)
    for m in pat.finditer(page, start):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return m.end()
    raise ValueError("unbalanced <%s> in rendered HTML" % tag)


def top_level_items(inner, tag="li"):
    """Split the inner HTML of a list into its top-level <li> bodies."""
    items, pos = [], 0
    while True:
        m = re.compile(r"<%s\b[^>]*>" % tag, re.I).search(inner, pos)
        if not m:
            return items
        end = balanced_end(inner, m.start(), tag)
        items.append(inner[m.end():end - len("</%s>" % tag)])
        pos = end


def fold_hints(page, label_re):
    pattern = re.compile(r"<p>((?:(?!</p>).)*?)</p>\s*<ol\b[^>]*>", re.S | re.I)
    out, pos, groups = [], 0, 0
    while True:
        m = pattern.search(page, pos)
        if not m:
            break
        if not re.search(label_re, m.group(1), re.I):
            out.append(page[pos:m.end()])
            pos = m.end()
            continue
        ol_start = page.index("<ol", m.start(), m.end())
        ol_end = balanced_end(page, ol_start, "ol")
        inner = page[page.index(">", ol_start) + 1:ol_end - len("</ol>")]
        details = "".join('<details class="tplab-hint"><summary>Hint %d</summary>\n%s\n</details>\n' % (i, body.strip())
                          for i, body in enumerate(top_level_items(inner), 1))
        out.append(page[pos:ol_start])
        out.append('<div class="tplab-hints">\n%s</div>' % details)
        pos, groups = ol_end, groups + 1
    out.append(page[pos:])
    return "".join(out), groups


HEADING = re.compile(r"<h([1-6])\b[^>]*>(.*?)</h\1>", re.S | re.I)
CONTAINERS = re.compile(r"<(/?)(blockquote|ol|ul|table|details|div|li)\b[^>]*>", re.I)


def split_sections(page):
    """[(level, text, heading_html, body_html)], split at headings that are not inside a container."""
    cuts = []
    for m in HEADING.finditer(page):
        depth = 0
        for c in CONTAINERS.finditer(page, 0, m.start()):
            depth += -1 if c.group(1) else 1
        if depth == 0:
            cuts.append(m)
    sections = [(0, "", "", page[:cuts[0].start()] if cuts else page)]
    for i, m in enumerate(cuts):
        end = cuts[i + 1].start() if i + 1 < len(cuts) else len(page)
        text = html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        sections.append((int(m.group(1)), text, m.group(0), page[m.end():end]))
    return sections


def selfcheck_html(spec):
    public = {k: spec[k] for k in ("id", "kind", "salt", "sha256", "width") if k in spec}
    label = html.escape(spec.get("label", "Your value"))
    return ('<div class="tplab-selfcheck tplab-box" data-spec="%s">\n<p><strong>Self-check.</strong> %s</p>\n'
            '<input type="text" aria-label="%s" autocomplete="off"> <button type="button">Check</button> '
            '<span class="tplab-result" aria-live="polite"></span>\n</div>\n'
            % (html.escape(json.dumps(public), quote=True), label, label))


def assemble(sections, checks):
    placed = set()
    out, i = [], 0
    while i < len(sections):
        level, text, head, body = sections[i]
        j = i + 1
        group = body
        while j < len(sections) and sections[j][0] > level > 0:  # subsections belong to this section
            group += sections[j][2] + sections[j][3]
            j += 1
        if level and text.startswith(COLLAPSE):
            out.append(head + '\n<details class="tplab-closing"><summary>Show (only after you have written your answers)</summary>\n'
                       + group + "\n</details>\n")
            for spec in checks:
                if text.startswith(spec["after"]):
                    raise ValueError("self-check %s targets a folded closing section" % spec["id"])
            i = j
            continue
        extra = ""
        for spec in checks:
            if spec["id"] not in placed and level and text.startswith(spec["after"]):
                extra += selfcheck_html(spec)
                placed.add(spec["id"])
        out.append(head + body + extra)
        i += 1
    missing = [s["id"] for s in checks if s["id"] not in placed]
    if missing:
        raise ValueError("no heading starts with the 'after' text of self-check(s): %s" % ", ".join(missing))
    return "".join(out)


def load_checks(path):
    if not path:
        return []
    if under_answers(path):
        raise ValueError("refused: the checks file is under an answers folder: %s" % path)
    data = json.load(open(path, encoding="utf-8"))
    checks = data.get("checks", data) if isinstance(data, dict) else data
    for spec in checks:
        for field in ("id", "after", "kind", "salt", "sha256"):
            if field not in spec:
                raise ValueError("self-check %r lacks the field %r" % (spec.get("id"), field))
        if set(spec) - {"id", "after", "label", "kind", "salt", "sha256", "width"}:
            raise ValueError("self-check %s has unknown fields %s (plain values are never accepted)"
                             % (spec["id"], sorted(set(spec) - {"id", "after", "label", "kind", "salt", "sha256", "width"})))
        if spec["kind"] == "band" and not spec.get("width"):
            raise ValueError("band self-check %s needs a width" % spec["id"])
    return checks


def build(md_path, out_path, seed_path=None, checks_path=None, hints_label=DEFAULT_HINTS, link_images=False):
    if under_answers(md_path):
        raise ValueError("refused: the input is under an answers folder: %s" % md_path)
    if not out_path.lower().endswith(".html"):
        raise ValueError("the output must be a .html file: %s" % out_path)
    if os.path.abspath(out_path) == os.path.abspath(md_path):
        raise ValueError("the output would overwrite the input")
    markdown, prepare = load_markdown()
    text = open(md_path, encoding="utf-8").read()
    title_match = re.search(r"^#\s+(.+)$", text, re.M)
    title = title_match.group(1).strip() if title_match else os.path.basename(md_path)
    body = markdown.markdown(prepare(protect_tabs(text), wrap_code=False), extensions=EXTENSIONS, output_format="html")
    body = body.replace(TAB, "\t")
    body = embed_images(body, os.path.dirname(os.path.abspath(md_path)), link_images)
    body = re.sub(r"<table>", '<div class="tplab-table"><table>', body)
    body = re.sub(r"</table>", "</table></div>", body)
    body, hint_groups = fold_hints(body, hints_label)
    checks = load_checks(checks_path)
    body = assemble(split_sections(body), checks)

    seed_html = ""
    if seed_path:
        if under_answers(seed_path):
            raise ValueError("refused: the seed module is under an answers folder: %s" % seed_path)
        seed_src = open(seed_path, encoding="utf-8").read()
        if "</script" in seed_src.lower():
            raise ValueError("the seed module contains '</script'")
        seed_html = ('<section id="tplab-seed" class="tplab-box"><p><strong>Your parameters.</strong> '
                     'Type your learner key; the page computes your values with the series\' seed function.</p>\n'
                     '<input type="text" aria-label="Your learner key" autocomplete="off" spellcheck="false">\n'
                     '<div class="tplab-params"></div></section>\n'
                     '<script>\n%s\n</script>\n' % seed_src)
    first_h1_end = re.search(r"</h1>", body)
    if seed_html and first_h1_end:
        body = body[:first_h1_end.end()] + "\n" + seed_html + body[first_h1_end.end():]
    else:
        body = seed_html + body
    page = ("<!doctype html>\n<html lang=\"%s\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n<title>%s</title>\n"
            "<style>%s</style>\n</head>\n<body>\n%s\n<script>%s</script>\n</body>\n</html>\n"
            % ("en", html.escape(title), CSS, body, RUNTIME_JS))
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    return {"hint_groups": hint_groups, "self_checks": len(checks), "seed": bool(seed_path), "bytes": len(page.encode("utf-8"))}


# ---------------------------------------------------------------- --check

LOADING_ATTRS = {"src", "srcset", "poster", "data", "background", "lowsrc", "action", "formaction"}
LOADING_HREF_TAGS = {"link", "base", "image", "use"}
EXTERNAL = re.compile(r"^\s*(?:[a-z][a-z0-9+.-]*:|//)", re.I)
SAFE_SCHEMES = re.compile(r"^\s*(?:data|blob|about|javascript):", re.I)
NETWORK_JS = re.compile(r"\bfetch\s*\(|XMLHttpRequest|WebSocket|EventSource|importScripts|\bimport\s*\(|sendBeacon")


class PageScan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.findings, self.scripts, self.styles, self.stack, self.pre = [], [], [], [], []
        self._in, self._buf = None, []

    def handle_starttag(self, tag, attrs):
        if tag not in ("br", "img", "input", "meta", "link", "hr", "source", "base", "wbr", "col", "area", "embed", "track"):
            self.stack.append(tag)
        for name, value in attrs:
            value = value or ""
            urls = [u.strip().split(" ")[0] for u in value.split(",")] if name == "srcset" else [value]
            loads = name in LOADING_ATTRS or (name == "href" and tag in LOADING_HREF_TAGS)
            for url in urls:
                if loads and EXTERNAL.match(url) and not SAFE_SCHEMES.match(url):
                    self.findings.append("external resource: <%s %s=\"%s\">" % (tag, name, url[:80]))
            if name == "style":
                self.styles.append(value)
        if tag in ("script", "style", "pre"):
            self._in, self._buf = tag, []

    def handle_startendtag(self, tag, attrs):  # <br />: a start tag with no end tag to match
        self.handle_starttag(tag, attrs)
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        elif tag in self.stack:
            self.findings.append("unbalanced </%s>" % tag)
            while self.stack and self.stack.pop() != tag:
                pass
        else:
            self.findings.append("stray </%s>" % tag)
        if tag == self._in:
            {"script": self.scripts, "style": self.styles, "pre": self.pre}[tag].append("".join(self._buf))
            self._in = None

    def handle_data(self, data):
        if self._in:
            self._buf.append(data)


def read_deny(path):
    if not path:
        return []
    values = []
    for line in open(path, encoding="utf-8-sig").read().split("\n"):
        line = line.rstrip("\r")
        if line.strip() and not line.lstrip().startswith("#"):
            values.append(line.strip())
    return values


def md_code_blocks(text):
    """The text of every fenced block of the sheet, blockquoted ones included."""
    blocks, fence, cur = [], None, []
    for line in text.split("\n"):
        quoted = line.startswith(">")
        body = (line[2:] if line.startswith("> ") else line[1:]) if quoted else line
        s = body.lstrip()
        if fence is None and s.startswith(("```", "~~~")):
            fence, cur, indent = s[:3], [], len(body) - len(s)
        elif fence is not None and s.startswith(fence) and s.strip("`~ ") == "":
            blocks.append("\n".join(cur))
            fence = None
        elif fence is not None:
            cur.append(body[indent:] if body[:indent].strip() == "" else body)
    return blocks


def check_page(page_path, deny_path=None, source_md=None):
    raw = open(page_path, encoding="utf-8").read()
    text = html.unescape(raw)
    findings = []
    for m in re.finditer(r"answers[/\\]+[A-Za-z0-9_.-]", text, re.I):
        findings.append("path inside answers/: ...%s..." % text[max(0, m.start() - 30):m.end() + 30].replace("\n", " "))
    for value in read_deny(deny_path):
        if value in raw or value in text:
            findings.append("deny-listed value present: %r" % value[:60])
    scan = PageScan()
    scan.feed(raw)
    scan.close()
    findings += scan.findings
    for tag in scan.stack:
        if tag not in ("html", "body", "p", "li", "head", "td", "th", "tr"):
            findings.append("unclosed <%s>" % tag)
    for css in scan.styles:
        for m in re.finditer(r"url\(\s*['\"]?([^'\")]+)|@import\s+(?:url\()?\s*['\"]?([^'\";)]+)", css, re.I):
            url = m.group(1) or m.group(2)
            if EXTERNAL.match(url) and not SAFE_SCHEMES.match(url):
                findings.append("external resource in CSS: %s" % url[:80])
    for js in scan.scripts:
        m = NETWORK_JS.search(js)
        if m:
            findings.append("network call in an inline script: %s" % m.group(0))
    if source_md:
        src = open(source_md, encoding="utf-8").read()
        md_heads = [re.sub(r"\s+#*\s*$", "", h).strip() for h in re.findall(r"^#{1,6}\s+(.+)$", strip_fences(src), re.M)]
        page_heads = [html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip() for m in HEADING.finditer(raw)]
        md_plain = [re.sub(r"[`*_]", "", h) for h in md_heads]
        page_heads = [re.sub(r"[`*_]", "", h) for h in page_heads]
        if md_plain != page_heads:
            findings.append("heading sequence differs from the source (%d vs %d headings)" % (len(md_plain), len(page_heads)))
        pres = [p.rstrip("\n") for p in scan.pre]  # the parser already decoded the entities
        k = 0
        for block in md_code_blocks(src):
            while k < len(pres) and pres[k] != block:
                k += 1
            if k == len(pres):
                findings.append("code block not found byte-equal, in order: %r" % block[:60])
                break
            k += 1
        for name, pat_md, pat_html in (("table", r"^\s*>?\s*\|[ :-]*-[ :|-]*\|\s*$", r"<table\b"),):
            n_md = len(re.findall(pat_md, strip_fences(src), re.M))
            n_html = len(re.findall(pat_html, raw))
            if n_md != n_html:
                findings.append("%s count differs: %d in the source, %d in the page" % (name, n_md, n_html))
    return findings


def strip_fences(text):
    out, fence = [], None
    for line in text.split("\n"):
        s = line.lstrip("> ").lstrip() if line.startswith(">") else line.lstrip()
        if fence is None and s.startswith(("```", "~~~")):
            fence = s[:3]
            continue
        if fence is not None:
            if s.startswith(fence) and s.strip("`~ ") == "":
                fence = None
            continue
        out.append(line)
    return "\n".join(out)


# ---------------------------------------------------------------- --test-seed

NODE_RUNNER = r"""
const fs = require("fs"), vm = require("vm");
// a page has TextEncoder/TextDecoder; a bare vm context does not
const ctx = { console: console, TextEncoder: TextEncoder, TextDecoder: TextDecoder }; vm.createContext(ctx);
try { vm.runInContext(fs.readFileSync(process.argv[2], "utf8"), ctx, { filename: process.argv[2] }); }
catch (e) { process.stderr.write("seed module failed to load: " + e.stack + "\n"); process.exit(3); }
if (typeof ctx.tplabSeed !== "function") { process.stderr.write("the seed module defines no function tplabSeed(key)\n"); process.exit(3); }
const lines = fs.readFileSync(0, "utf8").split("\n").filter(l => l.length > 0);
for (const line of lines) {
  let r; try { r = ctx.tplabSeed(JSON.parse(line)); } catch (e) { r = { error: String(e && e.message || e) }; }
  process.stdout.write(JSON.stringify(r === undefined ? null : r) + "\n");
}
"""

PY_LOADER = r"""
import importlib.util, json, os, sys
path, func = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.dirname(os.path.abspath(path)))
spec = importlib.util.spec_from_file_location("tplab_ref", path)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
fn = getattr(mod, func)
sys.stdin.reconfigure(encoding="utf-8"); sys.stdout.reconfigure(encoding="utf-8")
for line in sys.stdin.read().split("\n"):
    if not line:
        continue
    try:
        r = fn(json.loads(line))
    except Exception as e:
        r = {"error": "%s: %s" % (type(e).__name__, e)}
    print(json.dumps(r, ensure_ascii=False, sort_keys=True))
"""


def read_keys(path):
    raw = open(path, encoding="utf-8-sig", newline="").read()
    lines = raw.split("\n")
    if lines and lines[-1] == "":
        lines.pop()  # the file's final newline ends the last key; it is not one more key
    lines = [l[:-1] if l.endswith("\r") else l for l in lines]
    if path.lower().endswith(".jsonl"):
        return [json.loads(l) for l in lines]
    return lines  # a blank line is the empty key, on purpose


def canonical(value):
    if isinstance(value, dict):
        return {k: (True if k == "error" else canonical(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [canonical(v) for v in value]
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def run_lines(cmd, keys, shell=False):
    feed = "".join(json.dumps(k, ensure_ascii=False) + "\n" for k in keys)
    proc = subprocess.run(cmd, input=feed.encode("utf-8"), capture_output=True, shell=shell, timeout=600)
    if proc.returncode != 0:
        raise EnvironmentError("%s exited %d: %s" % (cmd if shell else os.path.basename(cmd[0]), proc.returncode,
                                                    proc.stderr.decode("utf-8", "replace").strip()[-400:]))
    out = [l for l in proc.stdout.decode("utf-8").replace("\r\n", "\n").split("\n") if l.strip()]
    if len(out) != len(keys):
        raise EnvironmentError("%s printed %d results for %d keys" % (cmd if shell else os.path.basename(cmd[0]), len(out), len(keys)))
    try:
        return [json.loads(l) for l in out]
    except ValueError as e:
        raise EnvironmentError("output is not one JSON object per line: %s" % e)


def test_seed(seed_js, ref, keys_path, node=None):
    keys = read_keys(keys_path)
    if not keys:
        raise UsageError("the keys file holds no key")
    node_bin = shutil.which(node or "node")
    if not node_bin:
        raise EnvironmentError("node not found (%s): install Node.js 18+ or pass --node PATH" % (node or "node"))
    if not os.path.isfile(seed_js):
        raise EnvironmentError("seed module not found: %s" % seed_js)
    with tempfile.TemporaryDirectory() as tmp:
        runner = os.path.join(tmp, "run_seed.js")
        open(runner, "w", encoding="utf-8").write(NODE_RUNNER)
        got = run_lines([node_bin, runner, os.path.abspath(seed_js)], keys)
    m = re.fullmatch(r"(.+\.py):([A-Za-z_]\w*)", ref)
    if m and os.path.isfile(m.group(1)):
        want = run_lines([sys.executable, "-I", "-B", "-c", PY_LOADER, os.path.abspath(m.group(1)), m.group(2)], keys)
    else:
        want = run_lines(ref, keys, shell=True)
    mismatches = 0
    for key, js, py in zip(keys, got, want):
        a, b = canonical(py), canonical(js)
        if a == b:
            continue
        mismatches += 1
        print("MISMATCH key=%s" % json.dumps(key))
        if isinstance(a, dict) and isinstance(b, dict):
            for field in sorted(set(a) | set(b)):
                if a.get(field, "<absent>") != b.get(field, "<absent>"):
                    raw_py, raw_js = py.get(field, "<absent>"), js.get(field, "<absent>")  # error texts shown as written
                    print("  %-14s ref=%s" % (field, json.dumps(raw_py)))
                    print("  %-14s js =%s" % ("", json.dumps(raw_js)))
        else:
            print("  ref=%s\n  js =%s" % (json.dumps(a), json.dumps(b)))
    verdict = "PASS" if mismatches == 0 else "FAIL"
    print("SEED PORT %s: %d keys, %d mismatches (empty key included: %s)" % (verdict, len(keys), mismatches, "" in keys))
    return PASS if mismatches == 0 else FAIL


# ---------------------------------------------------------------- command line

def take(args, flag, default=None, has_value=True):
    if flag not in args:
        return default
    i = args.index(flag)
    if not has_value:
        del args[i]
        return True
    if i + 1 >= len(args):
        raise UsageError("%s needs a value" % flag)
    value = args[i + 1]
    del args[i:i + 2]
    return value


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
        except (AttributeError, ValueError):
            pass
    args = list(argv)
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return ENV
    if "--test-seed" in args:
        seed_js, ref, keys, node = take(args, "--test-seed"), take(args, "--ref"), take(args, "--keys"), take(args, "--node")
        if not (seed_js and ref and keys) or args:
            raise UsageError("--test-seed needs --ref and --keys (no default keys: name them)")
        return test_seed(seed_js, ref, keys, node)
    if "--hash-check" in args:
        i = args.index("--hash-check")
        if len(args) < i + 3:
            raise UsageError("--hash-check ID VALUE")
        check_id, value = args[i + 1], args[i + 2]
        del args[i:i + 3]
        tol, width = take(args, "--tol"), take(args, "--width")
        entry = hash_entry(check_id, value, float(tol) if tol else None, float(width) if width else None)
        entry = {"id": entry["id"], "after": "<heading text>", "label": "<what the learner enters>", **entry}
        print(json.dumps(entry, indent=2))
        return PASS
    if "--check" in args:
        page, deny, source = take(args, "--check"), take(args, "--deny"), take(args, "--source")
        if args:
            raise UsageError("unknown arguments: %s" % " ".join(args))
        findings = check_page(page, deny, source)
        for f in findings:
            print("FAIL " + f)
        print("HTML CHECK %s: %s (%d findings)" % ("PASS" if not findings else "FAIL", page, len(findings)))
        return PASS if not findings else FAIL
    seed, checks, deny = take(args, "--seed"), take(args, "--checks"), take(args, "--deny")
    hints = take(args, "--hints-label", DEFAULT_HINTS)
    link = take(args, "--link-images", False, has_value=False)
    if len(args) != 2:
        raise UsageError("build needs exactly TP.md and OUT.html")
    try:
        info = build(args[0], args[1], seed, checks, hints, link)
    except ValueError as e:
        print("BUILD FAIL: %s" % e)
        return FAIL
    print("wrote %s: %d bytes, %d hint group(s), %d self-check(s), seed field: %s"
          % (args[1], info["bytes"], info["hint_groups"], info["self_checks"], "yes" if info["seed"] else "no"))
    findings = check_page(args[1], deny, args[0])
    for f in findings:
        print("FAIL " + f)
    print("HTML CHECK %s (%d findings)" % ("PASS" if not findings else "FAIL", len(findings)))
    return PASS if not findings else FAIL


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except UsageError as e:
        print("usage error: %s\n" % e)
        print(__doc__)
        sys.exit(ENV)
    except (EnvironmentError, subprocess.TimeoutExpired) as e:
        print("ENV ERROR: %s" % e)
        sys.exit(ENV)
    except Exception:  # a crash of this tool is never a PASS or a FAIL
        import traceback
        traceback.print_exc()
        print("ENV ERROR: md2html.py crashed (see above)")
        sys.exit(ENV)
