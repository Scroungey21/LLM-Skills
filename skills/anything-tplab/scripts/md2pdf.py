"""Render a TP written in Markdown to a printable A4 PDF.

usage:  python md2pdf.py TP03.md [TP03.pdf]
needs:  pip install markdown pymupdf

Images are resolved relative to the Markdown file. Page numbers and the TP title
are stamped in the footer. Only a CSS subset is supported (PyMuPDF Story), so keep
styling to headings, tables, code, blockquotes and images.

The Markdown file is never modified. Three things that would render badly are
fixed in memory only, so do not write a "layout fixer" that edits the source:
- a list that starts right after a paragraph line is given its blank line;
- a fenced code block inside a blockquote (an Expected block) stays a code block;
- long code lines wrap on the page (unbroken runs such as paths are cut every 80
  characters). The source keeps the exact code, so learners should copy code
  from the .md or the starter files, not from the PDF.
Nested lists need 4 spaces of indentation; 2 spaces render as one flat list.

This PDF is the printable twin of the HTML page (template D): the same source, so
the attr_list classes ({.step}, {.concept}, {.check}) disappear, step headings get
their numbers, raster pictures print at half their pixel width (at most 380 pt wide: PRINT_SCALE), folds print as quotes, and each guess box's "Reveal" moves to a
closing section "Your guesses: the answers", since paper cannot fold it.
"""
import io
import os
import re
import sys

import markdown

CSS = """
body { font-family: sans-serif; font-size: 10.5pt; line-height: 1.35; }
h1 { font-size: 18pt; margin-bottom: 4pt; }
h2 { font-size: 14pt; margin-top: 14pt; border-bottom: 1px solid #999; }
h3 { font-size: 12pt; margin-top: 10pt; }
code { font-family: monospace; font-size: 9.5pt; background-color: #f2f2f2; }
pre { font-family: monospace; font-size: 9pt; background-color: #f2f2f2;
      padding: 6pt; border: 1px solid #ccc; white-space: pre-wrap; }
table { border-collapse: collapse; margin: 6pt 0; }
th, td { border: 1px solid #888; padding: 3pt 6pt; font-size: 9.5pt; }
th { background-color: #e6e6e6; }
blockquote { border-left: 3px solid #555; margin-left: 0; padding-left: 8pt;
             background-color: #f7f7f7; }
img { max-width: 100%; }
"""

EXTENSIONS = ["tables", "fenced_code", "sane_lists", "attr_list", "md_in_html", "toc"]
LIST_ITEM = re.compile(r"\s*(?:[-*+]|\d+[.)])\s")
CODE_WIDTH = 80  # characters of 9 pt monospace that fit in the code box


def split_long_tokens(code_line):
    """pre-wrap breaks lines only at spaces; cut longer unbroken runs (paths, hashes) so nothing is clipped."""
    pieces = re.sub(r"\S{%d,}" % (CODE_WIDTH + 1),
                    lambda m: "\n".join(m.group(0)[i:i + CODE_WIDTH] for i in range(0, len(m.group(0)), CODE_WIDTH)),
                    code_line)
    return pieces.split("\n")


STEP_HEAD = re.compile(r"^(#{1,6})\s+(.*?)\s*(\{:?[^}]*\})\s*$")


def twin_markdown(text):
    """The printable twin of an HTML-first sheet (template D): number the {.step} headings, which
    the page shows as badges, and move each guess box's "Reveal" to a closing section, because
    paper cannot fold it (VERIFY-3)."""
    lines, out, reveals, number, fence = text.split("\n"), [], [], 0, None
    i = 0
    while i < len(lines):
        line = lines[i]
        s = line.lstrip("> ").lstrip()
        if s.startswith(("```", "~~~")):
            fence = None if fence and s.startswith(fence) else (fence or s[:3])
        m = STEP_HEAD.match(line) if fence is None else None
        if m and ".part" in m.group(3):
            number = 0
        elif m and ".step" in m.group(3):
            number += 1
            line = "%s %d. %s %s" % (m.group(1), number, m.group(2), m.group(3))
        if fence is None and GUESS.match(line):
            j = i
            while j < len(lines) and lines[j].startswith(">"):
                j += 1
            block = lines[i:j]
            cut = next((k for k, l in enumerate(block) if REVEAL.match(l)), None)
            if cut is not None:
                reveals.append(["**Guess %d.** %s" % (len(reveals) + 1, GUESS.sub("", block[0]).strip()), ""]
                               + [re.sub(r"^>\s?", "", l) for l in block[cut:]])
                block = block[:cut] + ["> *Answer: \"Your guesses\" at the end, guess %d.*" % len(reveals)]
            out += block
            i = j
            continue
        out.append(line)
        i += 1
    if reveals:
        out += ["", "## Your guesses: the answers", ""]
        for r in reveals:
            out += r + [""]
    return "\n".join(out)


GUESS = re.compile(r"^>\s*\*\*Guess first:?\*\*:?")
REVEAL = re.compile(r"^>\s*\*\*Reveal:?\*\*:?")


def prepare(text, wrap_code=True, print_twin=True):
    """Return a copy of the Markdown that the renderer handles well (see the module docstring).

    wrap_code=False keeps every code line exactly as written (md2html.py uses it: a browser scrolls).
    print_twin=False leaves step numbers and reveals to the page (md2html.py)."""
    if print_twin:
        text = twin_markdown(text)
    out, fence, fence_quoted = [], None, False
    lines = text.split("\n")
    for i, line in enumerate(lines):
        quoted = line.startswith(">")
        if fence is None and not line.strip() and out and out[-1].startswith(">") and out[-1] != ">":
            nxt = next((x for x in lines[i + 1:] if x.strip()), "")
            if nxt.startswith(">") and not REVEAL.match(nxt):
                # Python-Markdown merges two quotes that only blank lines separate (a fold would vanish
                # into the box before it): a comment line between them keeps them two quotes.
                out.extend(["", "<!-- -->"])
        body = (line[2:] if line.startswith("> ") else line[1:]) if quoted else line
        stripped = body.lstrip()
        if fence is None and stripped.startswith(("```", "~~~")):
            fence, fence_quoted = stripped[:3], quoted
            # inside a quote, fences are flattened: use an indented code block, which needs a blank line first
            out.append(">" if quoted else line)
            continue
        if fence is not None:
            if stripped.startswith(fence) and stripped.strip("`~ ") == "":
                fence = None
                out.append(">" if fence_quoted else line)
            else:
                code_line = body if fence_quoted else line
                for piece in (split_long_tokens(code_line) if wrap_code else [code_line]):
                    out.append("> " + "    " + piece if fence_quoted else piece)
            continue
        if LIST_ITEM.match(body) and out:
            prev = out[-1]
            prev_quoted = prev.startswith(">")
            prev_body = (prev[2:] if prev.startswith("> ") else prev[1:]) if prev_quoted else prev
            is_text = prev_body.strip() and not prev_body[:1].isspace() and not LIST_ITEM.match(prev_body)
            if is_text and prev_quoted == quoted:
                out.append(">" if quoted else "")
        out.append(line)
    return "\n".join(out)


PRINT_SCALE = 0.5      # a screenshot prints at half its pixel width (1 px = 1 pt would fill the page)
PRINT_MAX_PT = 380     # and never wider than this (the text column is about 495 pt)
IMG_TAG = re.compile(r'<img[^>]*?src="([^"]+\.(?:png|jpe?g))"[^>]*?>', re.I)


def scale_images(html, base):
    """Print each raster picture at PRINT_SCALE of its pixel width, so a sheet of step pictures does not
    run to twice the pages of its words. Only the print twin does this; the HTML page keeps the pictures."""
    import pymupdf

    def one(m):
        path = os.path.join(base, m.group(1))
        try:
            width = pymupdf.Pixmap(path).width
        except (OSError, ValueError, RuntimeError):
            return m.group(0)
        pt = min(round(width * PRINT_SCALE), PRINT_MAX_PT)
        return m.group(0).replace("<img", '<img style="width:%dpt"' % pt, 1)
    return IMG_TAG.sub(one, html)


def render(md_path, pdf_path):
    import pymupdf  # imported here so that md2html.py can reuse prepare() without PyMuPDF
    base = os.path.dirname(os.path.abspath(md_path))
    text = open(md_path, encoding="utf-8").read()
    title_match = re.search(r"^#\s+(.+)$", text, re.M)
    title = title_match.group(1).strip() if title_match else os.path.basename(md_path)
    html = scale_images(markdown.markdown(prepare(text), extensions=EXTENSIONS), base)

    story = pymupdf.Story(html=html, user_css=CSS, archive=pymupdf.Archive(base))
    page_rect = pymupdf.paper_rect("a4")
    content = page_rect + (50, 50, -50, -60)
    buffer = io.BytesIO()
    writer = pymupdf.DocumentWriter(buffer)
    more = True
    while more:
        device = writer.begin_page(page_rect)
        more, _ = story.place(content)
        story.draw(device)
        writer.end_page()
    writer.close()

    doc = pymupdf.open("pdf", buffer.getvalue())
    total = doc.page_count
    for i, page in enumerate(doc, 1):
        # the footer uses a built-in font: keep it to Latin-1
        safe_title = title.replace("—", "-").replace("–", "-").encode("latin-1", "replace").decode("latin-1")
        footer = f"{safe_title}  -  page {i}/{total}"
        page.insert_text((50, page_rect.height - 30), footer, fontsize=8, color=(0.4, 0.4, 0.4))
    doc.save(pdf_path, garbage=3, deflate=True)
    doc.close()
    return total


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(src)[0] + ".pdf"
    pages = render(src, dst)
    print(f"{dst}: {pages} pages")
