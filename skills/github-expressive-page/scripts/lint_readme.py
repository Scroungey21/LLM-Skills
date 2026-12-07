"""Lint a README for slop phrases and broken media.

    python lint_readme.py README.md

Exit 1 if there is any ERROR. WARN lines need a human read.
"""
import os
import re
import sys

BANNED = [
    "seamless", "robust", "powerful", "leverag", "cutting-edge", "cutting edge", "state-of-the-art",
    "next-generation", "revolutionary", "game-changing", "game changing", "blazing", "lightning-fast",
    "unleash", "unlock the power", "elevate", "empower", "supercharge", "harnessing", "harness the", "delve", "tapestry",
    "testament", "pivotal", "crucial", "vibrant", "dive into", "in today's", "whether you're a",
    "not just", "more than just", "at its core", "one-stop", "all-in-one", "enterprise-grade",
    "best-in-class", "comprehensive", "holistic", "journey", "happy coding", "intuitive",
    "user-friendly", "built with ❤",
]
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐✅❌]")
IMG = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)")
HTML_IMG = re.compile(r"<img\b[^>]*>", re.I)
MAX_GIF_MB = 10
WARN_IMG_MB = 1.5


def main(path):
    base = os.path.dirname(os.path.abspath(path))
    text = open(path, encoding="utf-8").read()
    lines = text.splitlines()
    errors, warns = [], []

    for i, line in enumerate(lines, 1):
        low = line.lower()
        if line.strip().startswith("```"):
            pass
        for w in BANNED:
            if w in low:
                warns.append(f"{i}: banned phrase '{w}': {line.strip()[:80]}")
        if line.startswith("#") and EMOJI.search(line):
            errors.append(f"{i}: emoji in heading")
        if re.match(r"\s*[-*]\s*" + EMOJI.pattern, line):
            errors.append(f"{i}: emoji bullet")
        if "—" in line:
            warns.append(f"{i}: em dash (use a period or comma)")
        if re.match(r"\s*[-*]\s+\*\*[^*]+\*\*\s*[-:–]", line):
            warns.append(f"{i}: bold-lead bullet (slop pattern unless the items really are a glossary)")
        if line.startswith("#") and re.match(r"#+\s+([A-Z][a-z]+\s+){2,}[A-Z]", line):
            warns.append(f"{i}: Title Case Heading")

    refs = []
    for m in IMG.finditer(text):
        refs.append((m.group(1), m.group(2)))
    for m in HTML_IMG.finditer(text):
        tag = m.group(0)
        src = re.search(r'src="([^"]+)"', tag)
        alt = re.search(r'alt="([^"]*)"', tag)
        refs.append((alt.group(1) if alt else "", src.group(1) if src else ""))
    for alt, src in refs:
        if not alt.strip():
            errors.append(f"image without alt text: {src}")
        elif alt.strip().lower() in ("screenshot", "image", "img", "gif"):
            errors.append(f"useless alt text '{alt}': {src}")
        if src.startswith("http"):
            if "shields.io" not in src and "user-attachments" not in src:
                warns.append(f"remote image (can vanish): {src}")
            continue
        fp = os.path.join(base, src.split("#")[0].split("?")[0])
        if not os.path.exists(fp):
            errors.append(f"image file missing: {src}")
            continue
        mb = os.path.getsize(fp) / 1048576
        if src.lower().endswith(".gif") and mb > MAX_GIF_MB:
            errors.append(f"GIF over {MAX_GIF_MB} MB ({mb:.1f}): {src}")
        elif mb > WARN_IMG_MB:
            warns.append(f"large media ({mb:.1f} MB): {src}")

    # first screen: roughly the first 25 lines should hold an image or a link to download/demo
    head = "\n".join(lines[:25])
    if not (IMG.search(head) or HTML_IMG.search(head)):
        warns.append("no image in the first 25 lines (first screen should show the project)")
    badges = len(re.findall(r"img\.shields\.io|badge", "\n".join(lines[:15])))
    if badges > 4:
        warns.append(f"{badges} badges near the top (keep it to 4 or fewer)")
    if len(lines) > 300:
        warns.append(f"{len(lines)} lines: move reference material to docs/")
    if not re.search(r"(?i)\blicen[cs]e\b", text):
        warns.append("no license mention")

    for e in errors:
        print("ERROR", e)
    for w in warns:
        print("WARN ", w)
    print(f"{len(errors)} error(s), {len(warns)} warning(s), {len(lines)} lines, {len(refs)} image(s)")
    sys.exit(1 if errors else 0)


main(sys.argv[1] if len(sys.argv) > 1 else "README.md")
