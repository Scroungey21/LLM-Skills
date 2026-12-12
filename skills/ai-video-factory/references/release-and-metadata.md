# Release and metadata (canonical, any channel)

Owner of the metadata format: this file. Folder mechanics stay in references/release-calendar.md.
Tools: tools/release/build_metadata.py (meta.json to titles, description, tags, manifest) and tools/release/ledger.py.

## meta.json (schema "video-meta-v1")
Required: slug, profile, title_candidates (exactly three), description.hook, description.body, tags, ai_disclosure.
Optional: chosen_title (must be one of the candidates), thumbnail, long_video, description.chapters
([{t, label}]), description.sources, description.credits, description.support_resources, made_for_kids,
privacy (must be "private" at build time).

## Limits (the builder fails on any breach)
- title: 100 characters.
- tags: 500 characters combined, comma-separated.
- description: 5,000 characters. Check the current YouTube limit before relying on it.
- forbidden terms: listed per channel (channel.json "forbidden_terms"). They may not appear anywhere in titles, tags or description.

## Outputs (the upload package)
titles.txt (chosen title first, then alternates), description.txt, tags.md (one fenced line, with the count in the header),
upload-manifest.json. The manifest uses the keys the release catalogue already reads: chosen_title, alt_titles_file,
description_file, tags_file, thumbnail, long_video, sources, status, privacy, auto_upload, metadata_format.
The manifest always has privacy "private" and auto_upload false. Nothing in this pipeline uploads.

## Profiles (metadata_format values in use)
| Profile | Channel | Title pattern | Notes |
|---|---|---|---|
| question-mechanism-v1 | Hidden Everyday Systems | "<question?> | <reflection>" | native scene timestamps; long URL placeholder in both descriptions |
| clip-card-v1 | ExampleChannel | caption-led | original link in description, owner's rights |
| (MT) | Material Trials | one line of physical fact | no episode numbers in public text |
| (news) | technews / LITMUS | per news-explainer subskill | alt titles and SEO tags per slug |
| abstract-long-v1 | Abstract | question or named event, specific noun, no channel names | see channels/abstract/CHANNEL.md |
| abstract-short-v1 | Abstract Shorts | one-line hook | links to the long video only after it is live |

## Ledger (LEDGER.json)
Top keys: schema_version, purpose, channel, cadence, entries[]. Each entry: slug, event_key, status, title,
release_date, source_urls, privacy. Statuses: draft, reviewed, ready_to_upload, scheduled, released.
- A new entry is draft and private. Moving to released needs an explicit confirmation step.
- The ledger is not proof a video is live. The owner checks the live channel.
- Duplicate guard: a slug, event_key or source URL already in the ledger refuses the add.

## Release-catalogue compatibility
The catalogue scanner looks for upload-manifest.json (or manifest.json / release-manifest.json). Any string key
containing the token "video" becomes a variant, and captions pair with it by key token. Keep long_video,
short_video and captions_long keys in the manifest so the scanner finds them.

## Automation order
meta.json -> build_metadata.py -> package folder -> ledger.py add (draft) -> owner review -> owner uploads by hand.
