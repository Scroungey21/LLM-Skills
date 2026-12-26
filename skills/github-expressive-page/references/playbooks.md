# Playbooks by project type

What the strong repos do, distilled from reading about 75 real READMEs (Mindustry, OpenRCT2, Cataclysm-DDA, OpenMW, devilutionX, BepInEx, SMAPI, Prism Launcher, PowerToys, ripgrep, lazygit, bat, fd, uv, Cecil, ILSpy, dnSpy, Dolphin, Excalidraw, anthropics/skills, superpowers and others) plus GitHub's own docs. "Observed" means seen in a README. "My call" means judgement.

## 0. Repo settings (all types)

- **Social preview:** PNG/JPG under 1 MB, 1280x640 recommended (640x320 minimum). Upload in Settings. Unset, GitHub shows a bland generated card.
- **Topics:** lowercase, digits, hyphens, up to 20, aim for 5 to 10. Say what the repo is.
- **About:** under 120 characters, matches README line one. Good: "A cat clone with syntax highlighting and Git integration" (bat). Noun, platform, difference.
- **README location:** `.github/`, root or `docs/`. Over 500 KiB is truncated. GitHub builds an outline from headings; a hand-written table of contents only helps past about 100 lines.
- **Paths:** relative image and link paths, so they follow branches and clones. Link text must stay on one line.
- **Alt text:** what the image conveys ("Game files screen showing 156 files checked"), never "screenshot".
- **Alerts** (`> [!NOTE]`, `> [!WARNING]`): one or two per page. Good for "needs your own copy of the game" or "work in progress".
- **Dark and light images:** `<picture>` with `prefers-color-scheme` sources, or the `#gh-dark-mode-only` / `#gh-light-mode-only` URL suffix.
- **Upload limits:** images and GIFs 10 MB; videos 10 MB free, 100 MB paid (mp4 H.264, mov, webm); other files 25 MB. Files committed to git follow git limits, but big binaries bloat every clone.
- **Files GitHub surfaces next to the README:** LICENSE, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY. Link them, do not paste them.
- **Releases:** installers and checksums go here, not in the tree.

## 1. Games, mods, patches, launchers, loaders

Observed:
- Identity first: logo or one screenshot, then one sentence. Mindustry's whole tagline is one line. Veloren names its inspirations in one sentence, which tells the genre faster than adjectives.
- A real in-game screenshot early, at the real resolution (OpenRCT2, devilutionX).
- Patches and re-implementations state the dependency on the original game in the install section: devilutionX, OpenMW, SpaceCadetPinball. sm64 lists a SHA-1 per supported ROM so people can verify.
- Loaders (BepInEx, SMAPI, Everest) answer "what does it do to my game" fast. SMAPI says it does not change game files.
- Players and developers are split: CKAN has "for players" and "for modders". For a patch or launcher, download comes first.
- Status honesty: zeldaret/tmc opens with a work-in-progress warning; OpenMW has a "Current status" section that admits side quests may break. This earns trust.
- Length 70 to 200 lines. Few badges (build, chat). Heroic opens with 16 badge links before the description: the anti-example.

Section order:
1. Logo (optional) + one sentence: what it patches or launches, which game, which OS.
2. One real screenshot or one short GIF of the main flow.
3. What you need (own copy of the game, OS, runtime) and install in 3 to 5 steps. Download first for players.
4. What it does, as plain bullets of concrete actions.
5. What it changes on disk, what it backs up, how to undo it.
6. Status: what works, what is rough, how it was tested.
7. Build from source, contribute, license.
8. Legal block (below).

Media: a launcher or patcher wants one cropped window shot plus one GIF of the core flow (pick install, check files, launch) rather than five static shots. In-game shots should show the thing the project made work (a level, a menu that used to hang), not a title screen.

### Legal block for fan patches and mods

Observed practice: no assets in the repo and say so; requires your own copy up front; verify with hashes instead of redistributing; trademark line naming the rights holder; "not endorsed by" for forks.

Plain wording (adapt):
> This is an unofficial, non-commercial fan project. It is not made by, affiliated with, or endorsed by <Publisher>. <Game> and related names are trademarks of <Owner>. This repo contains no game files or art, so you need your own legitimate copy. The code here is <License>.

A disclaimer does not remove takedown risk. Keep game files, extracted assets, keys and rips out of the repo and out of release zips. Say whether the tool changes game files in place, whether it keeps a backup, and how to undo.

## 2. Desktop apps and launchers

Observed: Prism, PowerToys, Files, Excalidraw use a theme-aware hero image. Prism states plainly that it is a fork and not endorsed by the original. Install is a link plus package badges. Anki's README is 33 lines because the website carries the pitch. Flow Launcher leads with a GIF and gives each feature its own image (443 lines, works as a mini site; a stretch for a small repo). Heroic's badge wall is the anti-example.

Order: logo + one sentence + link row (Download, Docs, Chat) → hero shot or one GIF → install and requirements → features, each with one line and optionally a shot → build, contribute, license.

Media: crop to the window. Use the real app with believable data. Same window size and theme across shots. One 8 to 10 s GIF of the main flow.

## 3. CLI and developer tools

Observed: one-line definition naming a comparison (bat is "a cat clone", fd is "an alternative to find" and says it does not aim to match all of find). Demo above the fold, or a benchmark table with the command and machine (ripgrep). Smallest useful command before any config. Install grouped by package manager, Windows entries included. A short honest "alternatives" section reads as confident. README past about 300 lines gets a TOC and moves reference to `docs/`.

Order: name + definition (0 to 4 badges) → demo GIF or output screenshot → why, in 3 to 6 concrete bullets with commands or numbers → install → smallest usage, common flags, link to docs → config/FAQ → build, contribute, license.

Media: terminal 80 to 100 columns, dark theme, large font, 5 to 12 s, one task per clip, end on the result. Generate from a script (VHS `.tape`, or asciinema + agg) so it can be redone.

## 4. Libraries, frameworks, reverse-engineering and preservation tools

Observed: Cecil's README is 13 lines because the wiki carries everything. ILSpy lists its artifacts (library, VS extension, CLI) because the real question is "which one do I want". dnSpy shows two short GIFs of the headline task. Dolphin has no images and points to the FAQ. Frameworks put a short code snippet on the first screen. Decompilation projects (sm64, tmc) state what the repo builds, which versions, how to verify, what you must supply, and show progress. Versions go in a table, not prose. Credit upstream work.

Library order: definition → why, 2 to 4 bullets → install → 10-line example → supported versions table → docs link → build, contribute, license, credits.

RE / preservation order: what this is and is not → what it builds or changes → what you must supply → how to verify (hashes) → status and progress → build steps → contributing → legal and credits.

Media: a GIF or screenshot of the tool doing its core job on a real sample. For a library, a code block beats an image. One diagram at most, kept to one screen (Mermaid renders on GitHub).

## 5. Web apps, portfolios, data projects

Observed: Excalidraw leads with a banner and a hosted demo link, the strongest thing a web app README can have. Next.js and Tailwind keep a tiny README and point to docs. Portfolio repos say what they are built with and how to run them, and put the live link in the About field.

Data projects: first screen shows one chart or table, then source and date of the data, how to re-run, license of the data. Provenance before methods.

## 6. AI skill and prompt repos

Observed: anthropics/skills explains what a skill is in a short paragraph, has a disclaimer, a folder map, and install steps per client. superpowers narrates what happens when you start a task, in first person, dry. opencode keeps it short.

Order: what each skill does in one line and when it triggers → one real example (input, what the agent did, the output) → install per client → folder layout → limits and known failure modes → license. Show before and after when the skill changes results. Do not claim measured gains without numbers.

## 7. Cross-cutting rules

1. The first screen decides it. Name, one sentence, something to look at, how to get it.
2. A sentence a stranger can repeat: `<Noun> for <platform> that <verb phrase>`.
3. Specific beats superlative. A number with its machine and command beats "fast".
4. Order the reader's questions: what is it, does it work for me, how do I get it, how do I use it, where do I get help, how do I help, license.
5. Install is copy-pasteable and names prerequisites. Test it in a clean folder.
6. Status is stated once, near the top.
7. README is an entry point, not a changelog, roadmap or wiki.
8. 0 to 4 badges in one row, each answering a real question (release, build, license, chat). Never badge the language or "made with love".
9. Link text says where it goes.
10. Dates, versions and screenshots rot. Prefer a "latest release" link to a hard-coded version. Regenerate demos from scripts.
11. License and credits visible.
