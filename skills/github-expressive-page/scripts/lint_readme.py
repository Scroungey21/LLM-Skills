"""Lint a README for slop phrases, hard-to-read sentences and broken media.

    python lint_readme.py README.md

Exit 1 if there is any ERROR. WARN lines need a human read.
Code blocks, inline code, link targets and HTML tags are not read as prose.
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
MAX_WORDS_STEP = 20       # a numbered step is an instruction
MAX_WORDS_TEXT = 25       # anything else is a description
MAX_SENTENCES = 6         # in one paragraph


def without_code(text):
    """Blank fenced blocks and HTML comments, keeping the line numbers."""
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    out, fence = [], None
    for line in text.split("\n"):
        mark = re.match(r"\s*(?:>\s*)*(```+|~~~+)", line)
        if fence:
            if mark and mark.group(1).startswith(fence):
                fence = None
            out.append("")
        elif mark:
            fence = mark.group(1)
            out.append("")
        else:
            out.append(line)
    return "\n".join(out)


def prose(text):
    """Keep only what a visitor reads as words, one output line per input line."""
    def tag(m):                       # an HTML tag keeps only its alt text
        alt = " ".join(re.findall(r'\balt="([^"]*)"', m.group(0)))
        return " " + alt + "\n" * m.group(0).count("\n")

    text = re.sub(r"<[a-zA-Z/][^>]*>", tag, text)
    text = re.sub(r"`[^`\n]*`", "code", text)
    text = re.sub(r"!\[([^\]]*)\]\([^)\n]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\([^)\n]*\)", r"\1", text)
    text = re.sub(r"https?://\S+", "link", text)
    text = re.sub(r"&#?\w+;", " ", text)
    return text.split("\n")


def long_text(lines):
    """Warn about sentences and paragraphs that pass the limits in writing.md."""
    blocks, block = [], None
    for i, line in enumerate(lines, 1):
        s = re.sub(r"^\s*(?:>\s*)+", "", line).strip()
        if not s or s.startswith("#") or re.match(r"[\s|:-]+$", s):
            block = None
        elif s.startswith("|"):
            blocks += [[i, MAX_WORDS_TEXT, cell] for cell in s.strip("|").split("|")]
            block = None
        else:
            item = re.match(r"([-*+]|\d+[.)])\s+(.*)", s)
            if item or block is None:
                step = item and item.group(1)[0].isdigit()
                block = [i, MAX_WORDS_STEP if step else MAX_WORDS_TEXT, item.group(2) if item else s]
                blocks.append(block)
            else:
                block[2] += " " + s

    warns = []
    for start, limit, body in blocks:
        sentences = [s for s in re.split(r"(?<=[.!?])[\"')*]*\s+", body) if re.search(r"\w", s)]
        for s in sentences:
            words = len([w for w in s.split() if re.search(r"\w", w)])
            if words > limit:
                warns.append(f"{start}: {words} words in one sentence (limit {limit}): {s[:60]}")
        if len(sentences) > MAX_SENTENCES:
            warns.append(f"{start}: {len(sentences)} sentences in one paragraph (limit {MAX_SENTENCES})")
    return warns


def main(path):
    base = os.path.dirname(os.path.abspath(path))
    text = open(path, encoding="utf-8").read()
    lines = text.splitlines()
    shown = without_code(text)
    read = prose(shown)
    errors, warns = [], []

    for i, line in enumerate(read, 1):
        low = line.lower()
        if ";" in line:
            warns.append(f"{i}: semicolon (write two sentences): {line.strip()[:80]}")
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

    warns += long_text(read)

    refs = []
    for m in IMG.finditer(shown):
        refs.append((m.group(1), m.group(2)))
    for m in HTML_IMG.finditer(shown):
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
