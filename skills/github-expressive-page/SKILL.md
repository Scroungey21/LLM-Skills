---
name: github-expressive-page
description: Build or rebuild a GitHub repository page (README, screenshots, demo GIFs, About text, topics, social preview, legal note) that is clear, good-looking and written in plain human language (rules based on ASD-STE100 Simplified Technical English). Covers games, game mods, patches and launchers, desktop apps, CLI and developer tools, libraries, reverse-engineering and preservation tools, web apps, data projects, and AI skill or prompt repos. Use whenever the user wants a README, a "good looking" or "intuitive" repo page, screenshots or GIFs for a repo, a repo made public, or says the README feels generic or AI-written. Also use to publish a new project to GitHub with a proper page.
---

# GitHub repo page

A repo page has one job: in the first screen a stranger must know what this is, see it, and know how to get it. Everything else is reference, so move it out of the README.

The method: understand the project by running it, pick the layout for its type, make real media, write short plain copy, check it with the linter, then publish.

## 0. Ground rules

- **Run the thing.** Screenshots, GIFs and claims come from the real project. Never mock up a UI, invent numbers, or describe a feature you did not see working. If a part is unfinished, the page says so.
- **Plain writing.** No marketing voice. Every line a visitor reads follows `references/writing.md` (plain English from ASD-STE100, with the owner's conditions on top). Read it before drafting and run `scripts/lint_readme.py` after.
- **Do not publish what is not the user's to publish.** Third-party art, game assets, keys, personal paths, usernames. Check before the first commit (section 6).
- **Visibility is the user's call.** Create the repo private unless they said public. Say how to flip it. Pushing to an existing public repo needs their explicit ask.

## 1. Learn the project (before writing anything)

1. Read the code layout, the docs, the git log. Find: what it is, who it is for, what it needs (OS, runtime, game copy), how it is installed or run, what works today, what is known broken.
2. Build and run it. Note the real commands that worked, with the real versions.
3. List the 3 to 6 things worth showing. For each, decide still or GIF (section 3).
4. Find the honest status: phase, version, test results, benchmark. Quote the project's own numbers, never round them up.

If you cannot run it (needs hardware, a license, a server), say so to the user and ask for screenshots instead of faking any.

## 2. Pick the type and layout

Classify, then follow the order in `references/playbooks.md`. The short version:

| Type | First screen | Then |
|---|---|---|
| Game, mod, patch, launcher | name + one sentence, one real in-game or UI shot | what you must own, download/install, what it changes and how to undo, status, legal |
| Desktop app | one sentence, hero screenshot or one GIF | install, features with a shot each, build |
| CLI / dev tool | one sentence naming what it replaces or resembles, demo GIF | install by platform, smallest command, flags, docs link |
| Library / framework | one sentence, a short code snippet | install, 10-line example, supported versions table, docs link |
| Reverse-engineering / preservation | what this is and is not, what you must supply | what it builds, how to verify (hashes), progress, build, credits |
| Web app / data | live link, one screenshot or chart | data source and date, run locally, license |
| AI skill / prompt repo | what each skill does and when it triggers | real example input and output, install, limits |

Rules for every type:
- The first ~600 px hold: name, one sentence, something to look at, how to get it. Badges, sponsors, announcements go after.
- One sentence a stranger can repeat: `<Noun> for <platform> that <specific verb>.` Name what it is compared to when a well-known thing exists.
- Smallest working example before options. Install steps copy-pasteable and tested.
- Status near the top, in plain words (alpha, phase 1, what is not built).
- README is an entry point. Long reference goes to `docs/` and gets a link.

## 3. Make the media

Details and scripts in `references/media.md`. Short version:

- **Screenshots:** real app, native resolution, cropped to the window, no desktop, no personal paths. Believable data. Same window size across a set. Name by content (`game-files.png`). One hero plus 3 or 4 supporting shots at most.
- **GIFs:** 5 to 12 s, 10 fps, about 800 px wide, one task per clip, hold the result 1 to 2 s, under 5 MB (hard limit 10 MB). Drive the app with a script (`scripts/window_capture.py`) so the clip is repeatable, then `scripts/frames_to_gif.py`.
- **Look at every frame set** (a contact sheet is enough) before keeping it. Cut loading dead time, mid-click cursor jitter, and anything private.
- **Social preview** 1280x640 PNG under 1 MB, big name, little text. Set it by hand in Settings (no API for it).
- Alt text says what the image shows, not "screenshot".
- Commit media under `docs/media/` (or `assets/`). Relative paths only. Game or app art you may not redistribute stays out of the repo.

## 4. Write the copy

- Clear first, then short, in the active voice. Merge two sentences into one when it still reads well, up to 20 words for an instruction and 25 for a description.
- A real subject in each sentence. Names of real files, flags, versions, numbers with their context. One name for one thing.
- No semicolons, no two-word verbs, no words that claim quality. Keep every hedge and condition.
- Admit limits. "Phase 1 is read-only" beats a long feature list that is half unbuilt.
- Say what the thing does to the user's disk and how to undo it, for anything that patches or installs.
- Headings in sentence case, no emoji headings, no badge wall (0 to 4 badges, each answers a question).
- Tables only for parallel facts (platform, version, command). Bullets only for parallel items.
- Cut the closing summary, the "Vision" section, the architecture essay. Put one paragraph and one diagram, then link.
- Beginners reading: define each term once, where it first appears.

## 5. Repo settings

Set with `gh repo edit` (description, topics, homepage). Details in `references/playbooks.md` section "Repo settings".

- About: under 120 characters, same sentence as the README opener, noun + platform + difference. No slogan.
- Topics: 5 to 10, lowercase, what the repo is (`game-launcher`, `avalonia`, `modding`), not mood words.
- Homepage: download or docs page, only if it exists.
- License file present and matching the README. Releases carry the installer and checksums when there is a binary.

## 6. Safety check before the first push

Run all of these and read the output yourself:
- `git ls-files` for binaries, art, fonts, game files, dumps. Anything not the user's own work stays out or goes in `.gitignore`.
- Secret scan: `git grep -nIE 'sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{12,}|api[_-]?key'` and check config files by eye.
- Personal paths and usernames in tracked text (`git grep -nI 'Users.<name>'`) and in screenshots.
- Third-party art inside screenshots. Fine to show in a private repo or as clear fair-use illustration of a launcher, but tell the user which shots contain it so they decide before going public.
- Fan patches and mods: add the legal block (section 7 of `references/playbooks.md`): unofficial, no assets in repo, you need your own copy, trademark line.

## 7. Check, then ship

1. `python scripts/lint_readme.py README.md`, then fix every ERROR, read every WARN. Run it on each page in `docs/` too. It cannot see passive voice, vague words or lost facts, so read the text yourself.
2. Render check: open the repo page (or `gh repo view --web`) and look at the first screen at normal width and on a phone width. Confirm images load, GIFs play, links resolve.
3. Re-read as the stranger: can they say what it is, see it, and run it in 60 seconds?
4. Create the repo (`gh repo create <name> --private --source . --push` or push to the named one), set About/topics, report the URL and the list of things the user must still do by hand (social preview, going public, license choice).

## Files

- `references/playbooks.md`: section orders per type, repo settings, legal wording, what strong repos do.
- `references/writing.md`: the owner's conditions, the STE rules, slop tells, banned phrases, before/after examples.
- `references/media.md`: screenshot and GIF production, size budgets, Windows capture workflow.
- `scripts/window_capture.py`: find a window by title, click, move, screenshot, record frames (Windows, Python + Pillow).
- `scripts/frames_to_gif.py`: crop and scale a frame folder into an optimised GIF with ffmpeg, and report size.
- `scripts/lint_readme.py`: banned phrases, semicolons, long sentences and paragraphs, emoji headings, missing alt text, missing image files, oversized media, first-screen check. Code blocks are skipped.
