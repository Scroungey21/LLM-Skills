#!/usr/bin/env python3
"""Metadata generator for any channel: meta.json -> titles, description, tags, upload manifest.

Shape matches the HES / technews release package, so release-catalog's scanner can read it:
  upload-manifest.json keys: chosen_title, alt_titles_file, description_file, tags_file, thumbnail,
  sources, status, privacy, auto_upload, metadata_format, long_video.

Limits enforced (exit 1 on violation):
  title <= 100 characters; tags <= 500 characters combined; description <= 5000 characters.
  Channel forbidden terms (channel.json "forbidden_terms") may not appear in titles, tags or description.
  privacy is always "private" and auto_upload always false; this tool never uploads.

Usage: build_metadata.py --meta meta.json --channel channel.json --outdir <package dir>
"""
import argparse, json, os, sys

TITLE_MAX, TAGS_MAX, DESC_MAX = 100, 500, 5000


def _chapters(items):
    return "\n".join(f"{c['t']} {c['label']}" for c in items)


def build(meta, channel):
    errs = []
    titles = meta.get("title_candidates", [])
    if len(titles) != 3:
        errs.append(f"need exactly 3 title candidates (have {len(titles)})")
    chosen = meta.get("chosen_title") or (titles[0] if titles else "")
    if chosen and chosen not in titles:
        errs.append("chosen_title must be one of title_candidates")
    for t in titles:
        if len(t) > TITLE_MAX:
            errs.append(f"title over {TITLE_MAX} characters: {t[:40]}...")

    d = meta.get("description", {})
    parts = [d.get("hook", "").strip(), d.get("body", "").strip()]
    if d.get("chapters"):
        parts.append("Chapters\n" + _chapters(d["chapters"]))
    if d.get("sources"):
        parts.append("Sources\n" + "\n".join(f"- {s}" for s in d["sources"]))
    if d.get("credits"):
        parts.append("Credits\n" + "\n".join(f"- {c}" for c in d["credits"]))
    if d.get("support_resources"):
        parts.append("If this topic affects you\n" + "\n".join(f"- {r}" for r in d["support_resources"]))
    description = "\n\n".join(p for p in parts if p)
    if len(description) > DESC_MAX:
        errs.append(f"description is {len(description)} characters (limit {DESC_MAX})")

    tags = [t.strip() for t in meta.get("tags", []) if t.strip()]
    tag_line = ",".join(tags)
    if len(tag_line) > TAGS_MAX:
        errs.append(f"tags are {len(tag_line)} characters combined (limit {TAGS_MAX})")

    banned = [b.lower() for b in channel.get("forbidden_terms", [])]
    haystack = " ".join(titles + [description, tag_line]).lower()
    for b in banned:
        if b and b in haystack:
            errs.append(f"forbidden term present: '{b}'")

    if meta.get("privacy", "private") != "private":
        errs.append("privacy must be 'private' at build time")
    return errs, {"chosen": chosen, "titles": titles, "description": description, "tag_line": tag_line, "tags": tags}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", required=True)
    ap.add_argument("--channel", required=True)
    ap.add_argument("--outdir", required=True)
    a = ap.parse_args(argv)
    try:
        meta = json.load(open(a.meta, encoding="utf8"))
        channel = json.load(open(a.channel, encoding="utf8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"bad input: {exc}", file=sys.stderr)
        return 2
    errs, out = build(meta, channel)
    if errs:
        for e in errs:
            print("FAIL", e)
        return 1
    os.makedirs(a.outdir, exist_ok=True)
    w = lambda name, text: open(os.path.join(a.outdir, name), "w", encoding="utf8").write(text)
    w("titles.txt", "\n".join([out["chosen"]] + [t for t in out["titles"] if t != out["chosen"]]) + "\n")
    w("description.txt", out["description"] + "\n")
    w("tags.md", f"YouTube upload tags, {len(out['tag_line'])}/{TAGS_MAX} characters combined\n\n```\n{out['tag_line']}\n```\n")
    manifest = {
        "channel": channel.get("channel"),
        "slug": meta.get("slug"),
        "metadata_format": meta.get("profile", "video-meta-v1"),
        "chosen_title": out["chosen"],
        "alt_titles_file": "titles.txt",
        "description_file": "description.txt",
        "tags_file": "tags.md",
        "thumbnail": meta.get("thumbnail", ""),
        "long_video": meta.get("long_video", ""),
        "sources": meta.get("description", {}).get("sources", []),
        "status": "ready_to_upload",
        "privacy": "private",
        "auto_upload": False,
        "made_for_kids": bool(meta.get("made_for_kids", False)),
        "ai_disclosure": meta.get("ai_disclosure", "unreviewed"),
    }
    w("upload-manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    print(f"OK: wrote {a.outdir}/ (titles, description {len(out['description'])}/{DESC_MAX}, tags {len(out['tag_line'])}/{TAGS_MAX})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
