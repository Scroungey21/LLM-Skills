# FILE: web.py
# WHAT: The only file that touches the network: pages, public search APIs and video transcripts.
# ROLE: connections
# TALKS TO: evidence.py
# EDIT HERE: AGENT, HOST_PAUSE, and assets/adapters.json to add a source.
# SCALES BY: fetches run in threads; each host still gets one request per HOST_PAUSE seconds.
# WHY LONG: fetching, parsing and the safety checks around them must stay together.

# ===== 1. SETUP: imports, settings, connections, tools =====
import html
import ipaddress
import json
import os
import re
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from html.parser import HTMLParser
from pathlib import Path

import evidence

AGENT = "scour-research/1.0 (+respects robots.txt)"
MAX_BYTES = 8_000_000
TIMEOUT = 25
HOST_PAUSE = float(os.environ.get("SCOUR_HOST_PAUSE", "1.0"))
RETRIES = 2
# Tests serve pages from this machine. Never set it for real research.
ALLOW_LOCAL = os.environ.get("SCOUR_ALLOW_LOCAL") == "1"
ADAPTER_FILE = Path(__file__).resolve().parents[2] / "assets" / "adapters.json"
ROBOTS, HOST_CLOCK, CLOCK_LOCK = {}, {}, threading.Lock()

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

class Blocked(Exception):
    """The page could not honestly be read. The message says why."""


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, stream, code, message, headers, address):
        check_public(address)
        return super().redirect_request(request, stream, code, message, headers, address)


OPENER = urllib.request.build_opener(SafeRedirect)


class PageParser(HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "template"}
    BLOCK = {"p", "div", "li", "tr", "br", "h1", "h2", "h3", "h4", "section", "article"}

    def __init__(self):
        super().__init__()
        self.text, self.links, self.title, self.published = [], [], "", ""
        self.skipping, self.in_title, self.href, self.anchor = 0, False, None, []

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if tag in self.SKIP:
            self.skipping += 1
        elif tag == "title":
            self.in_title = True
        elif tag == "a" and attributes.get("href"):
            self.href, self.anchor = attributes["href"], []
        elif tag == "meta" and not self.published:
            name = (attributes.get("property") or attributes.get("name") or "").lower()
            if name in {"article:published_time", "date", "datepublished", "pubdate"}:
                self.published = (attributes.get("content") or "")[:10]
        elif tag == "time" and attributes.get("datetime") and not self.published:
            self.published = attributes["datetime"][:10]
        if tag in self.BLOCK:
            self.text.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skipping:
            self.skipping -= 1
        elif tag == "title":
            self.in_title = False
        elif tag == "a" and self.href:
            self.links.append((self.href, " ".join("".join(self.anchor).split())))
            self.href = None

    def handle_data(self, data):
        if self.skipping:
            return
        if self.in_title:
            self.title += data
            return
        self.text.append(data)
        if self.href:
            self.anchor.append(data)


def check_public(url):
    """Refuse anything but public web addresses, so a page cannot point the crawler inward."""
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise Blocked("only http and https addresses are fetched")
    if ALLOW_LOCAL:
        return
    try:
        found = socket.getaddrinfo(parts.hostname, None)
    except socket.gaierror as error:
        raise Blocked(f"cannot resolve host: {error}") from error
    if any(not ipaddress.ip_address(info[4][0]).is_global for info in found):
        raise Blocked("refusing a private or local address")


# SPLIT: one dealing with the outside world, with its own failure to handle
def wait_for_host(url):
    host = urllib.parse.urlsplit(url).netloc
    with CLOCK_LOCK:
        start = max(time.monotonic(), HOST_CLOCK.get(host, 0.0))
        HOST_CLOCK[host] = start + HOST_PAUSE
    time.sleep(max(start - time.monotonic(), 0.0))


def download(url, token=None):
    """(bytes, headers, final url). Retries only when the server says try later."""
    check_public(url)
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    if token:
        # not copied to another host if the server redirects
        request.add_unredirected_header("Authorization", f"Bearer {token}")
    for attempt in range(RETRIES + 1):
        wait_for_host(url)
        try:
            with OPENER.open(request, timeout=TIMEOUT) as response:
                return response.read(MAX_BYTES), response.headers, response.geturl()
        except urllib.error.HTTPError as error:
            if error.code not in (429, 502, 503, 504) or attempt == RETRIES:
                raise Blocked(f"HTTP {error.code}") from error
        except (urllib.error.URLError, OSError) as error:
            if attempt == RETRIES:
                raise Blocked(f"network: {getattr(error, 'reason', error)}") from error
        time.sleep(HOST_PAUSE * 2 ** (attempt + 1))


# SPLIT: one dealing with the outside world, with its own failure to handle
def allowed_by_robots(url):
    parts = urllib.parse.urlsplit(url)
    root = f"{parts.scheme}://{parts.netloc}"
    if root not in ROBOTS:
        rules = urllib.robotparser.RobotFileParser()
        try:
            rules.parse(download(root + "/robots.txt")[0].decode("utf-8", "replace").splitlines())
        except Blocked as error:
            print(f"web.allowed_by_robots: no readable robots.txt on {parts.netloc} ({error})")
            rules.parse([])
        ROBOTS[root] = rules
    return ROBOTS[root].can_fetch(AGENT, url)


# SPLIT: one dealing with the outside world, with its own failure to handle
def pdf_text(body):
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "page.pdf"
        source.write_bytes(body)
        if shutil.which("pdftotext"):
            return subprocess.run(["pdftotext", str(source), "-"], capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", check=True).stdout
        try:
            from pypdf import PdfReader
        except ImportError as error:
            raise Blocked("a PDF, but neither pdftotext nor pypdf is installed") from error
        return "\n".join(page.extract_text() or "" for page in PdfReader(source).pages)


def read_page(url):
    """One page as {url, title, text, published, links}. Raises Blocked rather than guess."""
    if not allowed_by_robots(url):
        raise Blocked("robots.txt disallows it")
    body, headers, final = download(url)
    content = headers.get_content_type()
    page = {"url": final, "title": "", "published": "", "links": []}
    if content == "application/pdf" or body[:5] == b"%PDF-":
        return {**page, "text": pdf_text(body)}
    raw = body.decode(headers.get_content_charset() or "utf-8", "replace")
    if "html" not in content:
        return {**page, "text": raw}
    parser = PageParser()
    parser.feed(raw)
    text = re.sub(r"\n\s*\n+", "\n", "".join(parser.text)).strip()
    if len(text.split()) < 80 and re.search(r"(captcha|enable javascript|access denied|are you human)",
                                            text, re.I):
        raise Blocked("blocked or script-only page; try a browser and record it with 'add'")
    links = [(urllib.parse.urljoin(final, href), anchor) for href, anchor in parser.links]
    return {**page, "text": text, "title": " ".join(parser.title.split()), "published": parser.published,
            "links": links}


def adapters(extra_file=None):
    """Shipped adapters plus any the run added in its own adapters.json."""
    found = json.loads(ADAPTER_FILE.read_text("utf-8"))
    if extra_file and Path(extra_file).exists():
        found.update(json.loads(Path(extra_file).read_text("utf-8")))
    return found


def field(item, path):
    for part in path.split("."):
        item = item.get(part) if isinstance(item, dict) else None
    return item


def first_value(item, choices, values):
    """A choice is a field path, or a template such as https://site/{id} filled from the item."""
    for choice in choices:
        if "{" in choice:
            merged = {**values, **{key: value for key, value in item.items() if isinstance(value, str | int)}}
            return re.sub(r"\{(\w+)\}", lambda match: urllib.parse.quote(str(merged.get(match[1], ""))), choice)
        value = field(item, choice)
        if value:
            return str(value)
    return ""


def search(spec, query, pages=1, **options):
    """Run one adapter over several result pages. Returns items ready to be saved as sources."""
    values = {"language": "en", **spec.get("defaults", {}), **options, "query": query}
    found, cursor, token = [], "*", None
    if spec.get("token_env"):
        token = os.environ.get(spec["token_env"])
        if not token:
            raise Blocked(f"needs your own API key in the environment variable {spec['token_env']}")
    for index in range(pages):
        filled = {**values, "page": spec.get("first_page", 0) + index, "offset": index * 50, "cursor": cursor}
        address = re.sub(r"\{(\w+)\}", lambda match: urllib.parse.quote(str(filled[match[1]])), spec["url"])
        print(f"web.search: asking {urllib.parse.urlsplit(address).netloc} for '{query}' page {index + 1}")
        try:
            reply = json.loads(download(address, token)[0].decode("utf-8", "replace"))
        except json.JSONDecodeError as error:
            raise Blocked("the source did not answer with JSON") from error
        items = field(reply, spec["items"]) or []
        found += [shape_item(spec, item, values) for item in items]
        cursor = reply.get(spec.get("cursor", ""), cursor)
        if not items:
            break
    return [item for item in found if item["url"] and item["text"]]


# SPLIT: keeps its caller under the line cap
def shape_item(spec, item, values):
    text = html.unescape(re.sub(r"<[^>]+>", " ", first_value(item, spec["text"], values))).strip()
    title = html.unescape(first_value(item, spec["title"], values))
    metrics = {name: field(item, name) for name in spec.get("metrics", []) if field(item, name) is not None}
    return {"url": first_value(item, spec["link"], values), "title": " ".join(title.split())[:160], "text": text,
            "published": str(field(item, spec.get("date", "")) or "")[:10], "metrics": metrics,
            "author": str(field(item, spec.get("author", "")) or ""),
            "fidelity": spec["fidelity"], "type": spec["type"]}


def watch_video(url, comments=0):
    """Transcript and metadata through yt-dlp. Says which of the two it actually got."""
    if not shutil.which("yt-dlp"):
        raise Blocked("yt-dlp is not installed (pip install yt-dlp), so the video was not watched")
    check_public(url)
    with tempfile.TemporaryDirectory() as folder:
        command = ["yt-dlp", "--skip-download", "--write-info-json", "--write-subs", "--write-auto-subs",
                   "--sub-langs", "en.*,-live_chat", "--sub-format", "vtt", "-o", f"{folder}/video"]
        if comments:
            command += ["--write-comments", "--extractor-args", f"youtube:max_comments={comments}"]
        print(f"web.watch_video: asking yt-dlp for {url}")
        done = subprocess.run([*command, "--", url], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=600)
        details = Path(folder) / "video.info.json"
        if not details.exists():
            raise Blocked(f"yt-dlp failed: {done.stderr.strip()[-200:]}")
        info = json.loads(details.read_text("utf-8"))
        subtitles = sorted(Path(folder).glob("video*.vtt"))
        spoken = subtitle_text(subtitles[0].read_text("utf-8", "replace")) if subtitles else ""
    said = f"TRANSCRIPT\n{spoken}" if spoken else "NO TRANSCRIPT WAS AVAILABLE. The video was not watched."
    remarks = "\n".join(f"- {entry.get('text', '')}" for entry in info.get("comments") or [])
    text = f"{info.get('title', '')}\n{info.get('description', '')}\n{said}\nCOMMENTS\n{remarks}"
    return {"url": url, "title": info.get("title", url), "text": text,
            "published": evidence.plain_text(info.get("upload_date", "")),
            "fidelity": "transcript" if spoken else "metadata", "type": "community",
            "metrics": {key: info.get(key) for key in ("view_count", "like_count", "comment_count", "duration",
                                                        "channel_follower_count") if info.get(key) is not None}}


# SPLIT: a format conversion of its own
def subtitle_text(vtt):
    """Spoken words from a subtitle file, without timings or the repeats of rolling captions."""
    lines = []
    for line in vtt.splitlines():
        words = re.sub(r"<[^>]+>", "", line).strip()
        if not words or "-->" in words or words.startswith(("WEBVTT", "Kind:", "Language:")) or words.isdigit():
            continue
        if not lines or lines[-1] != words:
            lines.append(words)
    return " ".join(lines)

# ===== 3. RUN: what executes when this file is used =====
# (none: imported by the entrances)
