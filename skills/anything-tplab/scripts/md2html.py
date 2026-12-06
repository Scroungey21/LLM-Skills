"""Render a TP written in Markdown to one self-contained, offline HTML page (template D),
the learner's default face, and measure a page against the PAGE-3 budgets.

usage:
  build   python md2html.py TP01.md OUT.html [--theme studio|lab|atelier|theme.json]
                            [--seed seed.js] [--checks checks.json] [--deny deny.txt]
                            [--labels labels.json] [--hints-label REGEX] [--link-images]
                            [--enforce-budget]
  check   python md2html.py --check OUT.html [--deny deny.txt] [--source TP01.md]
  budget  python md2html.py --budget OUT.html | TP01.md
  hash    python md2html.py --hash-check ID VALUE [--tol T [--width W]]
  seed    python md2html.py --test-seed seed.js --ref "<command>" | module.py:function
                            --keys keys.txt [--node PATH]
needs:  pip install markdown   (node >= 18 only for --test-seed)

Exit codes (VERIFY-14): 0 PASS, 1 FAIL, 2 ENV ERROR or usage. A build exits 1 when its
--check fails, and also when --enforce-budget is given and --budget fails.

The Markdown is the source and is only read: this script writes one .html file and
never writes Markdown. Code blocks keep their exact text (tabs included); a browser
scrolls long lines instead of wrapping them (CORR-11). md2pdf.py renders the same
source as the printable twin.

Conventions read from the sheet (template D in references/tp-template.md):
- Hero: the H1, then a paragraph in italics only (the tag: "*TP01 · Part 3 · 30 min*"),
  a lead paragraph, a bullet list (the goal chips) and one image whose title is its
  caption (![alt](img/hero.png "Your goal")). Without the italic tag line there is no hero.
- Cards: attr_list classes on headings. {.concept} (add .you or .tool for the colour):
  a concept card; consecutive ones form the strip. {.step}: a step card, numbered through
  the page ({.part} restarts the count); its first paragraph is the "do" line.
  {.check}: the checkpoint box. {.setup}: a section whose body is folded.
- Folds: a blockquote whose first paragraph is only a bold label folds behind that
  label; one whose bold label ends with "?" ("Why SM_?") folds behind the question.
  A blockquote labelled "**Safety:**" (or Danger, Warning, Scope) is never folded: it becomes a
  visible box, and the build refuses one inside a {.setup} block.
- Guess and reveal: a blockquote that starts "**Guess first:**" and holds a paragraph
  starting "**Reveal:**"; everything from "Reveal" on is folded.
- "**Legend:** orange 1 = you type · cyan 2 = Blender fills in" becomes coloured dots
  (orange: you do this; cyan: the tool changes this). "**You should see:**" marks the
  exact expected line of a step. A bold text with "›" is a menu path. Two or more
  images in one paragraph sit side by side. An image of a local .svg file is inlined.
- A top-level paragraph after the last horizontal rule, with no heading after it, is the footer.
- Hints: a paragraph that starts with "Hints" and says "increasing strength" (bold or
  not), directly followed by a numbered list. Each item becomes a closed <details>
  "Hint n". --hints-label REGEX replaces the default pattern (another language);
  --labels takes a JSON object with any of the keys hints, guess, reveal, legend, see, safety,
  setup (regexes, setup is the summary text) for the other labels.
- Closing sections: headings that start with "Prediction answers", "Check yourself" or
  "Answers to the entry check" get their content folded in a closed <details>.
- Self-checks come from --checks (a JSON file of hashes, never plain values; build its
  entries with --hash-check). Each entry is placed at the end of the section whose
  heading starts with its "after" text.
- Seed: --seed names the series' classic-script module that defines tplabSeed(key);
  it is inlined into the page.
- Theme: a preset (studio: a dark tool UI; lab: light technical; atelier: warm paper)
  or a JSON file {"preset": ..., "--you": "#f5a623", ...} that overrides its variables.
  Fonts are system stacks: the page loads nothing from the network.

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
LABELS = {"hints": DEFAULT_HINTS, "guess": r"^guess first\b", "reveal": r"^reveal\b", "legend": r"^legend\b",
          "see": r"^you should see\b", "setup": "Open the setup", "safety": r"^(?:safety|danger|warning|scope)\b"}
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

# Per-series themes (PAGE-7): the nature's look line in subject-natures.md names the preset
# and any colours or fonts to take from the tool. --you: "you do this" (orange family);
# --tool: "the tool changes this" (cyan family); the same two colours as the annotations.
THEMES = {
    "studio": {"scheme": "dark", "--bg": "#1d1d1d", "--panel": "#2b2b2b", "--panel2": "#333333", "--ink": "#e8e8e8",
               "--dim": "#a9a9a9", "--line": "#3d3d3d", "--you": "#f5a623", "--tool": "#40d2ff", "--on-accent": "#1d1d1d",
               "--you-soft": "rgba(245,166,35,.15)", "--good": "#7bd88f", "--bad": "#ff8a8a", "--code": "#151515",
               "--check-bg": "linear-gradient(135deg,#2f3b23,#26301d)", "--check-line": "#4d6b2f",
               "--font": "Inter, \"Segoe UI\", system-ui, sans-serif",
               "--mono": "ui-monospace, \"Cascadia Mono\", Consolas, monospace"},
    "lab": {"scheme": "light", "--bg": "#f6f7f9", "--panel": "#ffffff", "--panel2": "#eef1f5", "--ink": "#16191d",
            "--dim": "#555c66", "--line": "#d5dae1", "--you": "#c2410c", "--tool": "#0e7490", "--on-accent": "#ffffff",
            "--you-soft": "rgba(194,65,12,.14)", "--good": "#1d6b2f", "--bad": "#a32020", "--code": "#eef1f5",
            "--check-bg": "#eaf5ea", "--check-line": "#9cc79c",
            "--font": "\"Segoe UI\", system-ui, -apple-system, Roboto, sans-serif",
            "--mono": "ui-monospace, \"Cascadia Mono\", Consolas, monospace"},
    "atelier": {"scheme": "light", "--bg": "#f6f1e7", "--panel": "#fffaf0", "--panel2": "#efe6d6", "--ink": "#2a2420",
                "--dim": "#6b6158", "--line": "#dccfb9", "--you": "#c2410c", "--tool": "#0f766e", "--on-accent": "#ffffff",
                "--you-soft": "rgba(194,65,12,.14)", "--good": "#3f6b1d", "--bad": "#a32020", "--code": "#efe8da",
                "--check-bg": "#eef3e2", "--check-line": "#b5c48f",
                "--font": "Charter, \"Sitka Text\", Cambria, Georgia, serif",
                "--mono": "ui-monospace, \"Cascadia Mono\", Consolas, monospace"},
}
THEME_VALUE = re.compile(r"^[#\w\s,.%()\"'+-]*$")

CSS = """
*{box-sizing:border-box;min-width:0}
html{background:var(--bg)}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 var(--font);overflow-x:clip;overflow-wrap:break-word}
.wrap{max-width:1040px;margin:auto;padding:0 max(4vw,16px) 24px}
img{max-width:100%;height:auto;display:block;border-radius:10px}
a{color:var(--tool)}
h1{font-size:clamp(30px,5vw,48px);line-height:1.06;font-weight:800;margin:.6em 0 .35em;text-wrap:balance}
h2{font-size:24px;line-height:1.2;margin:1.6em 0 .5em}
code{font-family:var(--mono);background:var(--code);padding:0 .25em;border-radius:4px}
pre{background:var(--code);border:1px solid var(--line);border-radius:8px;padding:10px 12px;overflow-x:auto;tab-size:4;font-size:13px}
pre code{padding:0;background:none;white-space:pre}
kbd{font:600 14px var(--font);background:var(--panel2);border:1px solid var(--line);border-bottom-width:3px;border-radius:6px;padding:1px 7px;white-space:nowrap}
.path{color:var(--you);font-weight:600}
.tplab-table{overflow-x:auto} table{border-collapse:collapse;margin:.5rem 0}
th,td{border:1px solid var(--line);padding:.3rem .55rem;vertical-align:top;text-align:left}
blockquote{border-left:4px solid var(--line);margin:.8rem 0;padding:.1rem .9rem;background:var(--panel2);border-radius:0 8px 8px 0}
details{margin-top:12px;background:var(--panel2);border-radius:10px;padding:8px 12px}
summary{cursor:pointer;font-weight:600;color:var(--tool)}
details p{margin:6px 0 2px}
.hero{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:clamp(20px,4vw,48px);align-items:center;padding:clamp(28px,5vw,64px) 0 28px}
.hero h1{margin:.2em 0 .35em}
.tag{display:inline-block;background:var(--you);color:var(--on-accent);font-weight:800;border-radius:999px;padding:3px 12px;font-size:14px}
.lead{color:var(--dim);font-size:18px;margin:0 0 18px}
.goals{display:flex;flex-wrap:wrap;gap:8px;padding:0;margin:0;list-style:none}
.goals li{background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:5px 12px;font-size:14px}
.goals strong{color:var(--you)}
.shot{position:relative;margin:0;border-radius:14px;overflow:hidden;box-shadow:0 18px 50px rgba(0,0,0,.35);border:1px solid var(--line)}
.shot img{border-radius:0}
.shot figcaption{position:absolute;left:10px;bottom:10px;background:rgba(0,0,0,.65);color:#fff;font-size:13px;padding:3px 9px;border-radius:6px}
.concept{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:12px 0 36px}
.c{background:var(--panel);border-radius:14px;padding:16px 18px;border:1px solid var(--line)}
.c h3{margin:0 0 4px;font-size:17px}.c p{margin:0;color:var(--dim);font-size:15px}
.c svg,.c img{width:100%;height:70px;margin-bottom:8px;object-fit:contain}
.c.you h3{color:var(--you)}.c.tool h3{color:var(--tool)}
.step{display:grid;grid-template-columns:64px minmax(0,1fr);gap:18px;margin:0 0 30px}
.num{width:56px;height:56px;border-radius:50%;background:var(--you);color:var(--on-accent);font-weight:800;font-size:24px;display:grid;place-items:center;box-shadow:0 0 0 6px var(--you-soft)}
.body{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:18px clamp(14px,2.5vw,24px)}
.body>h2,.body>h3{margin:0 0 6px;font-size:24px;line-height:1.15}
.do{font-size:17px;margin:0 0 12px}
.see strong{color:var(--tool)}
.pics{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:10px;margin:8px 0 4px}
.legend{display:flex;gap:16px;flex-wrap:wrap;font-size:14px;color:var(--dim);margin:8px 0 0}
.dot{display:inline-block;width:18px;height:18px;border-radius:50%;text-align:center;font:800 12px/18px var(--font);color:var(--on-accent);margin-right:6px}
.dot.you{background:var(--you)}.dot.tool{background:var(--tool)}
.fold p,.reveal p{color:var(--dim)}
.safety{border:2px solid var(--bad);border-radius:12px;padding:6px 18px;margin:0 0 24px;background:var(--panel)}
.safety>p:first-child strong{color:var(--bad)}
.guess{border:2px dashed var(--you);border-radius:12px;padding:10px 14px;margin-top:12px}
.guess>p:first-child strong{color:var(--you)}
.check{background:var(--check-bg);border:1px solid var(--check-line);border-radius:16px;padding:20px 24px;margin:6px 0 40px}
.check>h2{margin:0 0 10px}.check ul{margin:0;padding-left:20px}.check li{margin:3px 0}
.setup{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:6px 20px 14px;margin:0 0 30px}
.setup>h2{margin:.6em 0 0;font-size:20px}
.tplab-hints details summary{color:var(--you)}
.foot{color:var(--dim);font-size:13px;padding:0 0 24px}
.tplab-box{border:2px solid var(--tool);border-radius:12px;padding:.6rem .9rem;margin:1rem 0;background:var(--panel)}
.tplab-selfcheck input,.tplab-box input{font:inherit;padding:.2rem .4rem;max-width:100%}
.tplab-good{color:var(--good);font-weight:600}.tplab-bad{color:var(--bad);font-weight:600}
.tplab-note{color:var(--dim)}
@media(max-width:700px){.hero,.concept,.step{grid-template-columns:minmax(0,1fr)}.num{width:44px;height:44px;font-size:20px}}
"""


def theme_css(theme):
    """:root variables for a preset name or a theme JSON file (PAGE-7); values are checked, never url() or @import."""
    theme = theme or "lab"
    if theme in THEMES:
        spec = {"preset": theme}
    else:
        if not os.path.isfile(theme):
            raise ValueError("theme is neither a preset (%s) nor a file: %s" % (", ".join(THEMES), theme))
        spec = json.load(open(theme, encoding="utf-8"))
        if not isinstance(spec, dict) or spec.get("preset", "lab") not in THEMES:
            raise ValueError("a theme file is a JSON object whose \"preset\" is one of: %s" % ", ".join(THEMES))
    values = dict(THEMES[spec.get("preset", "lab")])
    for key, value in spec.items():
        if key == "preset":
            continue
        if key not in values:
            raise ValueError("unknown theme key %r (known: %s)" % (key, ", ".join(sorted(values))))
        if not isinstance(value, str) or not THEME_VALUE.match(value) or re.search(r"url\s*\(|expression", value, re.I):
            raise ValueError("theme value refused for %s: %r" % (key, value))
        values[key] = value
    if values["scheme"] not in ("light", "dark"):
        raise ValueError("theme scheme must be light or dark")
    return ":root{color-scheme:%s;%s}" % (values["scheme"], ";".join("%s:%s" % (k, v) for k, v in values.items() if k != "scheme"))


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


SVG_UNSAFE = re.compile(r"<script|<foreignObject|\son\w+\s*=|(?:xlink:)?href\s*=\s*[\"']\s*(?!#)", re.I)


def inline_svgs(page, base):
    """An image of a local .svg file is inlined, so its strokes and labels stay sharp and searchable (FIG-6)."""
    def repl(m):
        tag = m.group(0)
        src = html.unescape(re.search(r'\ssrc="([^"]*)"', tag).group(1))
        if re.match(r"^(?:[a-z][a-z0-9+.-]*:|//)", src, re.I) or not src.lower().endswith(".svg"):
            return tag
        path = os.path.normpath(os.path.join(base, src))
        if not os.path.isfile(path):
            raise ValueError("image not found: %s" % path)
        svg = open(path, encoding="utf-8").read()
        svg = re.sub(r"<\?xml.*?\?>|<!DOCTYPE[^>]*>|<!--.*?-->", "", svg, flags=re.S).strip()
        if not svg.startswith("<svg") or SVG_UNSAFE.search(svg):
            raise ValueError("refused SVG (script, event handler, link or not an <svg> root): %s" % path)
        alt = re.search(r'\salt="([^"]*)"', tag)
        label = ' role="img" aria-label="%s"' % alt.group(1) if alt and alt.group(1) else ' aria-hidden="true"'
        return "<svg" + label + svg[4:]
    return re.sub(r"<img\b[^>]*>", repl, page)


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


# ---------------------------------------------------------------- page components (PAGE-2, template D)

def plain(fragment):
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def lead_label(p_inner):
    """(label html, rest html) when a paragraph starts with a bold label, else None."""
    m = re.match(r"\s*<strong>(.*?)</strong>(.*)$", p_inner, re.S)
    return (m.group(1), m.group(2)) if m else None


def paragraph_body(rest):
    rest = re.sub(r"^\s*:?\s*", "", rest)
    if not rest.strip():
        return ""
    return rest if re.fullmatch(r"\s*<img\b[^>]*>\s*", rest) else "<p>%s</p>" % rest


def blockquote_component(inner, labels):
    """A labelled blockquote becomes a fold or a guess box; any other blockquote stays (None)."""
    m = re.match(r"\s*<p>(.*?)</p>", inner, re.S)
    head = lead_label(m.group(1)) if m else None
    if not head:
        return None
    label, rest = head
    after = inner[m.end():]
    text = plain(label)
    if re.search(labels["safety"], text, re.I):  # a safety box is never folded (PAGE-1)
        return '<div class="safety">\n%s</div>' % inner
    if re.search(labels["guess"], text, re.I):
        pos = 0
        for p in re.finditer(r"<p>(.*?)</p>", after, re.S):
            lab = lead_label(p.group(1))
            if lab and re.search(labels["reveal"], plain(lab[0]), re.I):
                reveal = paragraph_body(lab[1]) + after[p.end():]
                summary = html.escape(plain(lab[0]).rstrip(":").strip())
                return ('<div class="guess">\n%s%s<details class="reveal"><summary>%s</summary>\n%s</details>\n</div>'
                        % (m.group(0), after[pos:p.start()], summary, reveal))
        raise ValueError("a 'Guess first' box has no 'Reveal' paragraph: %s" % plain(inner)[:80])
    if not plain(rest):
        return '<details class="fold"><summary>%s</summary>\n%s</details>' % (label, after)
    if text.endswith("?"):
        return '<details class="fold"><summary>%s</summary>\n%s%s</details>' % (label, paragraph_body(rest), after)
    return None


def legend_html(rest):
    items = []
    for item in plain(rest).split("·"):
        m = re.fullmatch(r"\s*(orange|cyan)\s+(\S+)\s*=\s*(.+?)\s*", item)
        if not m:
            raise ValueError("legend item not understood (write 'orange 1 = you type'): %r" % item)
        colour = "you" if m.group(1) == "orange" else "tool"
        items.append('<span><span class="dot %s">%s</span>%s</span>' % (colour, html.escape(m.group(2)), html.escape(m.group(3))))
    return '<div class="legend">%s</div>' % "".join(items)


def components(page, labels):
    """Folds, guess boxes, legends, "you should see" lines, menu paths and picture rows."""
    out, pos = [], 0
    while True:
        start = page.find("<blockquote>", pos)
        if start < 0:
            break
        end = balanced_end(page, start, "blockquote")
        inner = page[start + len("<blockquote>"):end - len("</blockquote>")]
        made = blockquote_component(inner, labels)
        out.append(page[pos:start])
        out.append(made if made is not None else page[start:end])
        pos = end
    out.append(page[pos:])
    page = "".join(out)

    def para(m):
        lab = lead_label(m.group(1))
        if lab and re.search(labels["legend"], plain(lab[0]), re.I):
            return legend_html(lab[1].lstrip(" :"))
        if lab and re.search(labels["see"], plain(lab[0]), re.I):
            return '<p class="see">%s</p>' % m.group(1)
        if re.fullmatch(r"(?:\s*<img\b[^>]*>\s*){2,}", m.group(1)):
            return '<div class="pics">%s</div>' % m.group(1).strip()
        if re.fullmatch(r"\s*<img\b[^>]*>\s*", m.group(1)):
            return m.group(1).strip()  # a picture is a block of its own
        return m.group(0)
    page = re.sub(r"<p>(.*?)</p>", para, page, flags=re.S)
    return re.sub(r"<strong>([^<]*›[^<]*)</strong>", r'<strong class="path">\1</strong>', page)


def classes_of(head):
    m = re.search(r'\sclass="([^"]*)"', head)
    return m.group(1).split() if m else []


MARKS = {"step", "concept", "you", "tool", "check", "setup", "part"}


def strip_marks(head):
    """The card classes are consumed by layout(); a heading keeps only its other classes."""
    def repl(m):
        rest = [c for c in m.group(1).split() if c not in MARKS]
        return ' class="%s"' % " ".join(rest) if rest else ""
    return re.sub(r'\sclass="([^"]*)"', repl, head, count=1)


def hero_html(head, body):
    """H1 + italic tag line + lead + goal chips + hero picture, laid out as look A's hero; None if there is no tag line."""
    m = re.match(r"\s*<p><em>(.*?)</em></p>", body, re.S)
    if not m:
        return None
    rest, text, extra = body[m.end():], [head], []
    text.insert(0, '<span class="tag">%s</span>' % m.group(1))
    shot, pos = "", 0
    for block in re.finditer(r"\s*(<p>.*?</p>|<ul>.*?</ul>|<(blockquote|details|div|ol|table|pre)\b.*?</\2>|<hr\s*/?>|<img\b[^>]*>)",
                             rest, re.S):
        if rest[pos:block.start()].strip():
            extra.append(rest[pos:block.start()])  # never drop what the patterns do not know
        pos = block.end()
        b = block.group(1)
        img = re.fullmatch(r"(?:<p>\s*)?(<img\b[^>]*>)(?:\s*</p>)?", b, re.S)
        if img and not shot:
            cap = re.search(r'\stitle="([^"]*)"', img.group(1))
            shot = '<figure class="shot">%s%s</figure>' % (img.group(1), "<figcaption>%s</figcaption>" % cap.group(1) if cap else "")
        elif b.startswith("<p>") and len(text) == 2:
            text.append('<p class="lead">%s</p>' % b[3:-4])
        elif b.startswith("<ul>") and '<ul class="goals">' not in "".join(text):
            text.append('<ul class="goals">%s</ul>' % b[4:-5])
        else:
            extra.append(b)
    extra.append(rest[pos:])
    return '<header class="hero">\n<div>\n%s\n</div>\n%s\n</header>\n%s' % ("\n".join(text), shot, "\n".join(extra))


def concept_card(level, head, body, cls):
    pic = re.search(r"<p>\s*(<svg\b.*?</svg>|<img\b[^>]*>)\s*</p>|(<svg\b.*?</svg>|<img\b[^>]*>)", body, re.S)
    if pic:
        body = body[:pic.start()] + body[pic.end():]
        pic = pic.group(1) or pic.group(2)
    colour = " you" if "you" in cls else (" tool" if "tool" in cls else "")
    return '<div class="c%s">%s%s%s</div>\n' % (colour, pic or "", head, body)


def layout(page, labels):
    """Wrap the sections in look A's structure: hero, concept strip, step cards, checkpoint, setup, footer."""
    footer = ""
    last = list(re.finditer(r"<hr\s*/?>", page))
    if last:
        tail = page[last[-1].end():]
        if not HEADING.search(tail) and re.fullmatch(r"(?:\s*<p>.*?</p>)+\s*", tail, re.S):
            page, footer = page[:last[-1].start()], '<footer class="foot">%s</footer>\n' % tail.strip()
    sections = split_sections(page)
    out, i, number, strip = [sections[0][3]], 1, 0, []
    while i < len(sections):
        level, text, head, body = sections[i]
        j = i + 1
        cls = classes_of(head)
        head = strip_marks(head)
        while ({"step", "check", "setup"} & set(cls) and j < len(sections) and sections[j][0] > level
               and not {"step", "concept"} & set(classes_of(sections[j][2]))):  # deeper plain headings belong to the card
            body += sections[j][2] + sections[j][3]
            j += 1
        if "concept" in cls:
            strip.append(concept_card(level, head, body, cls))
            i = j
            continue
        if strip:
            out.append('<section class="concept" aria-label="Key ideas">\n%s</section>\n' % "".join(strip))
            strip = []
        hero = hero_html(head, body) if level == 1 else None
        if hero:
            out.append(hero)
        elif "step" in cls:
            number += 1
            body = re.sub(r"^(\s*)<p>(?!\s*<img)", r'\1<p class="do">', body, count=1)
            out.append('<article class="step"><div class="num">%d</div><div class="body">\n%s%s</div></article>\n'
                       % (number, head, body))
        elif "check" in cls:
            out.append('<section class="check">\n%s%s</section>\n' % (head, body))
        elif "setup" in cls:
            first = re.match(r"\s*<p>.*?</p>", body, re.S)  # one visible line says what the setup proves
            lead, body = (first.group(0), body[first.end():]) if first else ("", body)
            if 'class="safety"' in body:
                raise ValueError("a safety box would be folded inside the setup block: put it before the setup heading")
            out.append('<section class="setup">\n%s%s<details><summary>%s</summary>\n%s</details></section>\n'
                       % (head, lead, html.escape(labels["setup"]), body))
        else:
            if "part" in cls:
                number = 0
            out.append(head + body)
        i = j
    if strip:
        out.append('<section class="concept" aria-label="Key ideas">\n%s</section>\n' % "".join(strip))
    return "".join(out) + footer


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


def load_labels(path, hints_label):
    labels = dict(LABELS, hints=hints_label)
    if path:
        extra = json.load(open(path, encoding="utf-8"))
        unknown = set(extra) - set(LABELS)
        if not isinstance(extra, dict) or unknown:
            raise ValueError("labels file: a JSON object with keys among %s (unknown: %s)" % (", ".join(LABELS), sorted(unknown)))
        labels.update(extra)
    return labels


def build(md_path, out_path, seed_path=None, checks_path=None, hints_label=DEFAULT_HINTS, link_images=False,
          theme=None, labels_path=None):
    if under_answers(md_path):
        raise ValueError("refused: the input is under an answers folder: %s" % md_path)
    if not out_path.lower().endswith(".html"):
        raise ValueError("the output must be a .html file: %s" % out_path)
    if os.path.abspath(out_path) == os.path.abspath(md_path):
        raise ValueError("the output would overwrite the input")
    labels = load_labels(labels_path, hints_label)
    root_css = theme_css(theme)
    markdown, prepare = load_markdown()
    text = open(md_path, encoding="utf-8").read()
    title_match = re.search(r"^#\s+(.+?)(?:\s*\{[^}]*\})?\s*$", text, re.M)
    title = title_match.group(1).strip() if title_match else os.path.basename(md_path)
    body = markdown.markdown(prepare(protect_tabs(text), wrap_code=False, print_twin=False),
                             extensions=EXTENSIONS, output_format="html")
    body = body.replace(TAB, "\t")
    base = os.path.dirname(os.path.abspath(md_path))
    body = embed_images(inline_svgs(body, base), base, link_images)
    body = re.sub(r"<table>", '<div class="tplab-table"><table>', body)
    body = re.sub(r"</table>", "</table></div>", body)
    body, hint_groups = fold_hints(body, labels["hints"])
    body = components(body, labels)
    checks = load_checks(checks_path)
    body = layout(assemble(split_sections(body), checks), labels)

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
    first_h1_end = re.search(r"</header>", body) or re.search(r"</h1>", body)
    if seed_html and first_h1_end:
        body = body[:first_h1_end.end()] + "\n" + seed_html + body[first_h1_end.end():]
    else:
        body = seed_html + body
    page = ("<!doctype html>\n<html lang=\"%s\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n<title>%s</title>\n"
            "<style>%s%s</style>\n</head>\n<body>\n<div class=\"wrap\">\n%s\n</div>\n<script>%s</script>\n</body>\n</html>\n"
            % ("en", html.escape(title), root_css, CSS, body, RUNTIME_JS))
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
        md_heads = [re.sub(r"\s*\{:?[^}]*\}\s*$", "", re.sub(r"\s+#*\s*$", "", h)).strip()  # attr_list {.step} dropped
                    for h in re.findall(r"^#{1,6}\s+(.+)$", strip_fences(src), re.M)]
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


# ---------------------------------------------------------------- --budget (PAGE-3)

# (target, limit). Derived from look A ("Studio", TP01 part 3, the look the learner picked);
# references/design-rules.md PAGE-3 gives the measured values behind each number.
BUDGET = {
    "step_words": (30, 60),         # visible words per step card, title, do line, legend and summaries included
    "do_sentences": (1, 2),         # sentences in a step's do line: one action, plus at most one "you see" or second action
    "concept_cards": (3, 3),        # cards in the concept strip
    "concept_words": (20, 30),      # visible words per concept card
    "hero_words": (50, 70),         # tag, title, lead, goal chips, caption
    "page_words": (1500, 2000),     # visible words on the whole page (one TP)
    "paragraph_words": (30, 50),    # the longest visible paragraph or list item
    "code_lines": (6, 12),          # the longest visible code block, in lines (longer ones fold)
}
SEE_ONLY_SHARE = 3  # at most 1 step card in 3 (rounded down) may show a "you should see" line and no picture
WORD = re.compile(r"\S*\w\S*")
RULE_TAG = re.compile(r"\[(?:ALIGN|CONSIST|COPY|CORR|DEBUG|DELIV|ENV|FADE|FIG|KCHECK|MEASURE|PAGE|PREREQ|SAFE|SCAFF"
                      r"|STEP|THREAD|VERIFY|AP)-(?:\d+|\*)")  # the families of design-rules.md, and the anti-patterns
VOID = {"br", "img", "input", "meta", "link", "hr", "source", "base", "wbr", "col", "area", "embed", "track"}


class Budget(HTMLParser):
    """Visible words (folded <details> bodies, scripts, styles and SVG text left out), pictures and components."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.steps, self.cards, self.paras, self.codes, self.tags = [], [], [], [], [], []
        self.words = self.hero_words = self.svg_depth = 0
        self.count = {"img": 0, "img_visible": 0, "svg": 0, "hero": 0, "concept_strip": 0, "check": 0,
                      "fold": 0, "guess": 0, "hints": 0, "see": 0}
        self.step_labels = 0

    def where(self):
        hidden = folded = False
        for i, (tag, cls) in enumerate(self.stack):
            if tag in ("script", "style", "head", "title", "template", "svg"):
                hidden = True
            if tag == "details" and not any(t == "summary" for t, _ in self.stack[i + 1:]):
                folded = True
        return hidden, folded

    def nearest(self, test):
        for tag, cls in reversed(self.stack):
            if test(tag, cls):
                return tag, cls
        return None

    def handle_starttag(self, tag, attrs):
        cls = (dict(attrs).get("class") or "").split()
        hidden, folded = self.where()
        if tag in ("img", "svg") and not (tag == "svg" and self.svg_depth):
            self.count[tag] += 1
            if tag == "img" and not folded:
                self.count["img_visible"] += 1
            if self.steps and self.nearest(lambda t, c: "step" in c):
                self.steps[-1]["pics" if not folded else "folded_pics"] += 1
            if self.cards and self.nearest(lambda t, c: t == "div" and "c" in c):
                self.cards[-1]["pics"] += 1
        if tag == "svg":
            self.svg_depth += 1
        if "step" in cls and not re.fullmatch(r"h[1-6]", tag):
            self.steps.append({"title": "", "words": 0, "do": "", "pics": 0, "folded_pics": 0, "see": 0})
        if tag == "div" and "c" in cls and self.nearest(lambda t, c: "concept" in c):
            self.cards.append({"words": 0, "pics": 0})
        plain_fold = (tag == "details" and not {"reveal", "tplab-hint", "tplab-closing"} & set(cls)
                      and not self.nearest(lambda t, c: "guess" in c))
        for name, test in (("hero", tag == "header" and "hero" in cls), ("concept_strip", "concept" in cls and tag == "section"),
                           ("check", "check" in cls and tag == "section"), ("fold", plain_fold),
                           ("guess", "guess" in cls), ("hints", "tplab-hints" in cls), ("see", "see" in cls)):
            if test:
                self.count[name] += 1
                if name == "see" and self.steps and self.nearest(lambda t, c: "step" in c):
                    self.steps[-1]["see"] += 1
        if tag in ("p", "li"):
            self.paras.append(0)
        if tag == "pre" and not folded and not hidden:
            self.codes.append("")
        if tag == "br" and self.steps and self.nearest(lambda t, c: t == "p" and "do" in c):
            self.steps[-1]["do"] += "\n"  # a line break in the do line starts another action
        if tag not in VOID:
            self.stack.append((tag, cls))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack and self.stack[-1][0] == tag:
            self.stack.pop()
            if tag == "svg":
                self.svg_depth -= 1

    def handle_endtag(self, tag):
        if tag == "svg" and self.svg_depth:
            self.svg_depth -= 1
        while self.stack:
            if self.stack.pop()[0] == tag:
                break

    def handle_data(self, data):
        hidden, folded = self.where()
        if hidden:
            return
        if self.nearest(lambda t, c: t == "pre"):
            if not folded and self.codes:
                self.codes[-1] += data
            return
        self.tags += RULE_TAG.findall(data)  # folded text is learner text too
        if folded:
            return
        n = len(WORD.findall(data))
        self.words += n
        if self.paras and self.nearest(lambda t, c: t in ("p", "li")):
            self.paras[-1] += n
        if re.match(r"\s*Step\s+\d", data):
            self.step_labels += 1
        if self.nearest(lambda t, c: t == "header" and "hero" in c):
            self.hero_words += n
        if self.cards and self.nearest(lambda t, c: t == "div" and "c" in c):
            self.cards[-1]["words"] += n
        if self.steps and self.nearest(lambda t, c: "step" in c):
            step = self.steps[-1]
            step["words"] += n
            if self.nearest(lambda t, c: t in ("h2", "h3")) and len(step["title"]) < 80:
                step["title"] += data
            if self.nearest(lambda t, c: t == "p" and "do" in c):
                step["do"] += data


def sentences(text):
    parts = []
    for line in text.split("\n"):
        parts += re.split(r"(?<=[.!?])\s+(?=[A-Z0-9<(\"“])", re.sub(r"\s+", " ", line).strip())
    return len([s for s in parts if WORD.search(s)])


def measure(page_html):
    b = Budget()
    b.feed(page_html)
    b.close()
    headings = len(re.findall(r"<h[23]\b", page_html))
    return b, headings


def budget_report(path):
    """Print the PAGE-3 measures of a page (or of a sheet, rendered first) and return PASS or FAIL."""
    if path.lower().endswith(".md"):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "page.html")
            build(path, out)
            raw = open(out, encoding="utf-8").read()
    else:
        raw = open(path, encoding="utf-8").read()
    b, headings = measure(raw)
    over, notes = [], []

    def judge(name, value, what):
        target, limit = BUDGET[name]
        if value > limit:
            over.append("%s: %s > limit %s" % (what, value, limit))
        elif value > target:
            notes.append("%s: %s > target %s" % (what, value, target))

    steps = b.steps
    n_steps = len(steps) or max(b.step_labels, headings, 1)
    print("BUDGET %s" % path)
    print("  components: hero %s, concept cards %d, step cards %d, checkpoint %s, folds %d, guess boxes %d, hint groups %d"
          % ("yes" if b.count["hero"] else "no", len(b.cards), len(steps), "yes" if b.count["check"] else "no",
             b.count["fold"], b.count["guess"], b.count["hints"]))
    print("  page: %d visible words, %d pictures (<img>, %d visible, folded ones included in the count) + %d SVG diagrams"
          % (b.words, b.count["img"], b.count["img_visible"], b.count["svg"]))
    print("  per step%s: %.0f words, %.2f pictures (%d steps)"
          % (" card (mean)" if steps else " (no step cards: estimated from %s)" % ("'Step n' labels" if b.step_labels else "headings"),
             sum(s["words"] for s in steps) / n_steps if steps else b.words / n_steps, (sum(s["pics"] + s["folded_pics"] for s in steps) if steps
                                 else b.count["img"] + b.count["svg"]) / n_steps, n_steps))
    longest_code = max([len(c.strip("\n").split("\n")) for c in b.codes if c.strip()] or [0])
    print("  hero %d words, longest paragraph %d words, longest visible code block %d lines, rule tags %d"
          % (b.hero_words, max(b.paras or [0]), longest_code, len(b.tags)))
    if not steps:
        over.append("component set: no step cards ({.step} headings)")
    for i, s in enumerate(steps, 1):
        k = sentences(s["do"])
        print("  step %d %-34s %3d words, do line %d sentence(s), %d picture(s)%s%s"
              % (i, '"%s"' % s["title"].strip()[:32], s["words"], k, s["pics"],
                 " +%d folded" % s["folded_pics"] if s["folded_pics"] else "", ", a 'you should see' line" if s["see"] else ""))
        judge("step_words", s["words"], "step %d words" % i)
        judge("do_sentences", k, "step %d do-line sentences" % i)
        if k == 0:
            over.append("step %d: no do line (its first paragraph)" % i)
        if s["pics"] == 0 and not s["see"]:
            over.append("step %d: no picture, diagram or 'you should see' line" % i)
    see_only = [i for i, s in enumerate(steps, 1) if s["pics"] == 0 and s["see"]]
    if len(see_only) > len(steps) // SEE_ONLY_SHARE:  # a text result may stand in for the picture, on few cards
        over.append("step cards with only a 'you should see' line: %d (steps %s), more than 1 in %d"
                    % (len(see_only), ", ".join(map(str, see_only)), SEE_ONLY_SHARE))
    judge("concept_cards", len(b.cards), "concept cards")
    for i, c in enumerate(b.cards, 1):
        judge("concept_words", c["words"], "concept card %d words" % i)
        if not c["pics"]:
            over.append("concept card %d: no drawn diagram" % i)
    if b.count["hero"]:
        judge("hero_words", b.hero_words, "hero words")
    judge("page_words", b.words, "page words")
    judge("paragraph_words", max(b.paras or [0]), "longest paragraph words")
    judge("code_lines", longest_code, "longest visible code block lines")
    if b.tags:
        over.append("rule tags in the learner text: %d (%s)" % (len(b.tags), ", ".join(sorted(set(b.tags))[:6])))
    for line in over:
        print("  OVER LIMIT  " + line)
    for line in notes:
        print("  over target " + line)
    print("BUDGET %s: %s (%d over limit, %d over target)" % ("PASS" if not over else "FAIL", path, len(over), len(notes)))
    return PASS if not over else FAIL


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
    if "--budget" in args:
        page = take(args, "--budget")
        if args:
            raise UsageError("unknown arguments: %s" % " ".join(args))
        if not os.path.isfile(page):
            raise EnvironmentError("file not found: %s" % page)
        try:
            return budget_report(page)
        except ValueError as e:
            print("BUDGET FAIL: the sheet does not build: %s" % e)
            return FAIL
    seed, checks, deny = take(args, "--seed"), take(args, "--checks"), take(args, "--deny")
    hints = take(args, "--hints-label", DEFAULT_HINTS)
    theme, labels = take(args, "--theme"), take(args, "--labels")
    link = take(args, "--link-images", False, has_value=False)
    enforce = take(args, "--enforce-budget", False, has_value=False)
    if len(args) != 2:
        raise UsageError("build needs exactly TP.md and OUT.html")
    try:
        info = build(args[0], args[1], seed, checks, hints, link, theme, labels)
    except ValueError as e:
        print("BUILD FAIL: %s" % e)
        return FAIL
    print("wrote %s: %d bytes, %d hint group(s), %d self-check(s), seed field: %s"
          % (args[1], info["bytes"], info["hint_groups"], info["self_checks"], "yes" if info["seed"] else "no"))
    findings = check_page(args[1], deny, args[0])
    for f in findings:
        print("FAIL " + f)
    print("HTML CHECK %s (%d findings)" % ("PASS" if not findings else "FAIL", len(findings)))
    budget = budget_report(args[1]) if enforce else PASS
    return PASS if not findings and budget == PASS else FAIL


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
