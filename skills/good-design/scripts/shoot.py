#!/usr/bin/env python3
"""Headless screenshots of an HTML file at 1440, 768 and 390 px wide (Chrome or Edge, no other deps).

  python shoot.py page.html --out shots [--widths 1440,768,390] [--height 900] [--wait 600]
  python shoot.py http://localhost:5173/ --out shots

Writes shots/<name>-<width>.png. Look at every one before calling the page done.

Limit: headless Chrome will not lay a page out narrower than about 500 px; a 390 px shot is then a
crop of a wider layout and can hide (or invent) overflow. For phone widths, emulate the viewport in
a real browser tab instead (the Claude browser pane's resize_window at 390x844, then read
getBoundingClientRect / scrollWidth) and treat the 390 shot from this script as unverified.
"""
import argparse, os, shutil, subprocess, sys, tempfile, pathlib

CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome", "/usr/bin/chromium", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def find_browser():
    for n in ("chrome", "msedge", "google-chrome", "chromium"):
        p = shutil.which(n)
        if p: return p
    return next((c for c in CANDIDATES if os.path.exists(c)), None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--out", default="shots")
    ap.add_argument("--widths", default="1440,768,390")
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--wait", type=int, default=600, help="ms to let the page settle")
    a = ap.parse_args()
    b = find_browser()
    if not b: sys.exit("no Chrome or Edge found")
    url = a.target if a.target.startswith("http") else pathlib.Path(os.path.abspath(a.target)).as_uri()
    os.makedirs(a.out, exist_ok=True)
    name = pathlib.Path(a.target).stem if not a.target.startswith("http") else "page"
    for w in (int(x) for x in a.widths.split(",")):
        out = os.path.abspath(os.path.join(a.out, f"{name}-{w}.png"))
        with tempfile.TemporaryDirectory() as prof:
            cmd = [b, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={prof}",
                   f"--window-size={w},{a.height}", f"--virtual-time-budget={a.wait + 3000}",
                   f"--screenshot={out}", url]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        print(("ok   " if os.path.exists(out) else "FAIL ") + out)


if __name__ == "__main__":
    main()
