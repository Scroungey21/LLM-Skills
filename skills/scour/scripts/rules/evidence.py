# FILE: evidence.py
# WHAT: Decides whether a finding is supported, whether two texts are copies, and how far an idea can be trusted.
# ROLE: rules
# TALKS TO: nothing
# EDIT HERE: SOURCE_TYPES (trust per kind of source) and COPY_THRESHOLD.

# ===== 1. SETUP: imports, settings, connections, tools =====
import hashlib
import re
import unicodedata
import urllib.parse

# Trust levels 4 (strong) to 1 (very weak). Adapted from aggregate-deep-research/scripts/trust.py.
SOURCE_TYPES = {"systematic-review": 4, "official": 4, "primary-record": 4, "expert-analysis": 3,
                "reputable-press": 2, "study": 2, "community": 1, "vendor-marketing": 1,
                "aggregator": 1, "opinion": 1, "unknown": 1}
# The best level a reading can reach depends on how much of the source was actually seen.
FIDELITY_CAP = {"raw": 4, "transcript": 4, "summary": 2, "snippet": 1, "metadata": 1}
# What a sentence is. Only the first two can count as evidence.
CLAIM_KINDS = ["observation", "sourced-claim", "interpretation", "assumption", "hypothesis", "prediction"]
# Estimated share of common word windows at which two texts count as copies (experiment 3).
COPY_THRESHOLD = 0.5
# A competitor search counts as done after this many different queries on this many platforms.
SEARCHES_REQUIRED, PLATFORMS_REQUIRED = 3, 2
SHINGLE_WORDS = 5
# Chinese, Japanese and Korean are written without spaces, so each of their characters counts as a word.
WORD = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]|\w+")
NUMBER = re.compile(r"(?<![\w.])\d(?:[\d,]*\d)?(?:\.\d+)?")
INJECTION = re.compile(r"(ignore (all |any )?(previous|prior|above) instructions|disregard your instructions"
                       r"|you are now (an?|the) |system prompt:|do not tell the user)", re.I)
TRACKING = {"fbclid", "gclid", "ref", "si", "igshid"}

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

def canonical_url(url):
    """Same page, same string: tracking parameters, fragments and trailing slashes removed."""
    parts = urllib.parse.urlsplit(url.strip())
    query = [(name, value) for name, value in urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
             if not name.startswith("utm_") and name not in TRACKING]
    return urllib.parse.urlunsplit((parts.scheme.lower(), parts.netloc.lower(),
                                    parts.path.rstrip("/") or "/", urllib.parse.urlencode(query), ""))


def publisher(url):
    """Rough registrable domain. Two pages of one site are one publisher."""
    host = urllib.parse.urlsplit(url).hostname or url
    labels = host.removeprefix("www.").split(".")
    keep = 3 if len(labels) > 2 and len(labels[-2]) <= 3 and len(labels[-1]) == 2 else 2
    return ".".join(labels[-keep:])


def plain_text(text):
    text = unicodedata.normalize("NFKC", text)
    text = text.translate(str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
                                         "\u2013": "-", "\u2014": "-"}))
    return " ".join(text.split()).lower()


def words(text):
    return WORD.findall(plain_text(text))


def text_key(text):
    """Exact-duplicate key. Near matches are never merged by this, only by an explicit edge."""
    return hashlib.sha256(plain_text(text).encode()).hexdigest()[:20]


# SPLIT: keeps its caller under the line cap
def shingles(text):
    """Every window of SHINGLE_WORDS words, so an inserted header cannot shift the alignment."""
    found = words(text)
    spans = range(max(len(found) - SHINGLE_WORDS + 1, 0))
    return {hash_window(found[index:index + SHINGLE_WORDS]) for index in spans}


# SPLIT: keeps the hash choice in one named place
def hash_window(window):
    return int.from_bytes(hashlib.blake2b(" ".join(window).encode(), digest_size=8).digest(), "big")


def sketch(text, size=200):
    """The smallest window hashes: a fixed-size fingerprint that can be stored and compared."""
    return sorted(shingles(text))[:size]


def overlap(left, right, size=200):
    """Estimated Jaccard similarity of two sketches."""
    if not left or not right:
        return 0.0
    lowest = sorted(set(left) | set(right))[:size]
    shared = set(left) & set(right)
    return sum(1 for value in lowest if value in shared) / len(lowest)


def quote_problem(claim, quote, page, published, derived):
    """Why a finding must be refused, or None. The quote must be on the page, numbers in the quote."""
    if len(words(quote)) < 4:
        return "quote at least four words so the context is checkable"
    if plain_text(quote) not in plain_text(page):
        return "that quote is not in the saved page; copy it exactly, do not paraphrase"
    known = numbers(quote) | numbers(published)
    extra = numbers(claim) - known
    if extra and not derived:
        return f"number(s) {sorted(extra)} are not in the quote; widen it, or show arithmetic in --derived"
    return None


def numbers(text):
    return {match.replace(",", "") for match in NUMBER.findall(text or "")}


def injection_signs(text):
    """Phrases that try to instruct the reader. Flagged, never obeyed."""
    return sorted({match.group(0).lower() for match in INJECTION.finditer(text)})


def unseen_share_of(counts):
    """Good-Turing: share of further sightings expected to be new. counts = times each item was seen."""
    total = sum(counts)
    return sum(1 for count in counts if count == 1) / total if total else 1.0


def source_level(kind, fidelity):
    return min(SOURCE_TYPES.get(kind, 1), FIDELITY_CAP.get(fidelity, 1))


def confidence(support, against):
    """Evidence confidence from the graph alone, never from how good an idea sounds.

    support and against: [{publisher, level, kind}] for the findings linked to a subject.
    """
    counted = [item for item in support if item["kind"] in CLAIM_KINDS[:2]]
    publishers = {item["publisher"] for item in counted}
    if not counted:
        return "none"
    best = max(item["level"] for item in counted)
    if len(publishers) >= 3 and best >= 3 and not against:
        return "strong"
    if len(publishers) >= 2 and best >= 2:
        return "moderate"
    return "thin"


def challenge_status(level, searches, disproved, competitors, rejected):
    """Where an idea stands. It is never called validated or unique."""
    if rejected:
        return "rejected"
    if level == "none" and not searches:
        return "speculative"
    queries = {entry.lower() for entry in searches}
    platforms = {entry.split(":")[0] for entry in queries}
    if len(queries) < SEARCHES_REQUIRED or len(platforms) < PLATFORMS_REQUIRED or not disproved:
        return "insufficiently validated"
    if level in ("none", "thin"):
        return "insufficiently validated"
    return "survived challenge, competitors known" if competitors else "survived challenge"


def scope_statement(searches, competitors):
    """What the search for competitors can and cannot show. searches: 'platform:language:query'."""
    if competitors:
        return f"{competitors} competitor or substitute recorded after {len(searches)} searches."
    if not searches:
        return "No competitor search has been recorded."
    fields = [entry.split(":", 2) + ["", ""] for entry in searches]
    platforms = sorted({field[0] for field in fields if field[0]})
    languages = sorted({field[1] for field in fields if field[1]})
    return (f"No direct competitor recorded after {len(searches)} searches on {', '.join(platforms)} "
            f"in {', '.join(languages) or 'unstated languages'}. This does not show that none exists.")

# ===== 3. RUN: what executes when this file is used =====
# (none: this file only decides; connections and entrances act)
