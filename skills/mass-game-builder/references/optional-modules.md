# Optional modules (user-requested only)

Read this only when the user picks a module (R, L, P, T, A or B) or asks for one of these jobs by name.
**Never start a module on your own.** Before running one, ask how (see Rule 0 in `SKILL.md`): depth, how much the user wants to approve, anything to include or avoid.
Every module writes its results into the standard's files so nothing drifts: `_project/GAME_VISION.md`, `DECISIONS.md`, `_project/evidence/`.

## Contents
- Module R: Research, idea pitch, vision speccing
- Module L: Step-by-step build loop
- Module P: Juice and polish
- Module T: Playtest session
- Module A: Audit, remaster or remake an existing game (includes optional reference research)
- Module B: Port your game to Roblox
- Minecraft modpack notes (inside modules R, P, T, A); the modpack-only jobs are in `platform-minecraft.md`
- What Claude is good and bad at

## Module R: Research a game idea, then (optionally) spec the vision
**Use when** the user says they want to base the game on one they like, wants ideas, has a fuzzy concept, or wants their vision pinned down in detail.
Module R has three stages. The user can stop after any of them. Stage R3 is itself optional: offer it once at the end of R2, do not push.

### R1: Research
Use [game sources by problem](game-sources.md) when a library or tool is supplied. Reuse the existing answers. Track scope, source coverage, observations and one test per adopted idea in `assets/templates/REFERENCE_NOTES.md`. For a location use [the route test](real-places.md) and distinguish reconstruction from inspiration.
Ask only for missing decisions that would change the result, such as which games to study, depth or whether to pitch ideas.
1. Study what makes the reference game(s) fun and why players love them (search the web for current info; paraphrase, never copy text).
2. Name the **core loop** and the **core fantasy** (what the player should feel). Note what the genre's players expect and where games in it commonly fail.
3. Do not clone someone else's game or IP: borrow the loop, never characters, names or art.

### R2: Idea pitch (the agent suggests, the user chooses)
After the research, naturally propose **3 to 5 game ideas** (fewer if the user wants fewer). For each idea give:
- a one-line pitch and the **ONE twist** on the reference loop,
- the **core loop** (moment-to-moment, then per-minute),
- **conditions**: goal, win, fail, session length,
- **aspects**: players, camera, look, platform, rough scope (small / medium / large) and the main risk,
- why it could be fun, and what is hard about it.
Keep each to a short block so they compare easily. If the user is unsure, outline 2-3 small concept variants and prototype the best rather than polishing one concept forever.
Then ask: pick one, **mix elements** from several, or **describe your own idea** after reading these. Whatever they choose, restate it in three lines and get a yes before R3.
Set the **scope cap** now: what is explicitly out of the first version.

### R3: Questions-based vision speccing (optional, user-chosen)
**Purpose:** capture everything the user has in mind, in enough detail that building never needs to guess. Offer it right after the choice in R2 and ask which way they prefer:

**Path A: the user fills a markdown spec.**
1. First give the user the template: `assets/templates/VISION_SPEC_TEMPLATE.md` (copy it to `_project/VISION_SPEC.md` and show it / share it as a file). It covers pitch, feel, core loop, goal/win/fail, mechanics, controls, progression, content, story, multiplayer, look, audio, UI, platform, edge cases, scope and success tests.
2. Tell them they can leave "not sure" or "skip" anywhere and that plain bullets are fine.
3. When they hand it back, read all of it, then report: what is clear, what is missing, and any contradictions (for example "solo game" but a multiplayer section filled in).
4. Ask follow-up questions only about the gaps and contradictions (see the interview rules below), then update the file.

**Path B: the agent interviews the user, one question at a time.**
Go through the same topics in this order: pitch and twist, feel, core loop, goal/win/fail, mechanics (one by one), controls and camera, progression, content, story, players and multiplayer, look, audio, UI and tutorial, platform, edge cases, scope, success tests.
Interview rules:
- **One question at a time**, about one thing. Wait for the answer before asking the next. (This is deliberate: it overrides the "up to three questions" limit for this path only.)
- Use the ask-user tool with 2-4 options and a recommendation when the answer is a choice; use a plain open question when the answer is the user's own idea.
- After each topic, write the answers into `_project/VISION_SPEC.md` straight away and show a two-line recap so the user can correct it.
- Let the user say "skip", "not sure" or "you decide". For "you decide", choose the simplest option that serves the core loop, mark it as an agent decision in the spec and log it in `DECISIONS.md`.
- Follow up when an answer reveals a conflict or a hidden mechanic; do not follow up on cheap details (colors, key bindings): decide them and log them.
- Do not ask what the user already said in R1/R2 or in the template.

**Path C: hybrid.** The user fills what they can in the template; the agent interviews only for the empty and unclear parts.

**R3 output and exit gate**
- `_project/VISION_SPEC.md`: the full detailed spec in the template's shape, with no empty sections (each is answered, marked "skip" with a reason, or marked as an agent decision).
- Distil it into the compact `_project/GAME_VISION.md` (the one-pager the standard requires: pitch, goal, fail, camera, controls, fun source, out of scope, 30/60-second tests). Keep `GAME_VISION.md` short on purpose; the long spec is the reference, the one-pager is what every build step reads.
- Read the spec back in a short summary. Exit: the user approves it. Contradictions are resolved and logged in `DECISIONS.md`.
After R3, ask the Rule 0 question again (usually: continue with the standard Intake/Toolchain phases).

**Minecraft modpack addendum.** When the target is a Minecraft modpack, add `assets/templates/minecraft/VISION_SPEC_MODPACK_ADDENDUM.md` to the spec (platform and rig, world generation, content scope, art direction, audio source policy, licensing, slice order) and label every claim `[Verified]`, `[Unverified]` or `[Decision]`: each `[Unverified]` becomes a row in `_project/SPIKES.md`. If the user already has a vision spec, do not re-interview: read it, list its gaps and unverified claims, and ask only about those.

## Module L: Step-by-step build loop
**Use when** the user wants tight, hands-on pacing instead of phase-level pacing.
**Ask first:** approve every step or every few steps; which steps to include.
The loop sits **on top of** the phases: each loop step still uses the matching phase gate (G1-G5) and the standard's rules.
Rule: one small task at a time. Say in one or two lines what you are about to do, do it, run it, show evidence (screenshot, run log, test result),
ask the user before the next step. Commit to git after every step that works.
Suggested order (skip or reorder on request):
1. Detailed prompt: genre, core loop, feeling, platform, camera, controls. Explain the plan back and end with "Do you understand?" before building.
2. Mockups: a few concept screenshots; the user picks one style (goes into `STYLE_BIBLE.md`).
3. Characters and world: one Blender file per character; generate or source the model, rig and animate, import and check scale, pivot and animation names by looking.
4. **Grey box:** test the main mechanic with simple shapes only. If it is not fun with cubes it will not be fun with nice art. This is the go/no-go gate: change the design now, not the art.
5. Juice (module P), polish, optimize, refactor.
Do not add features before the grey-box loop is fun.

## Module P: Juice and polish
**Use when** the mechanic works and the user wants it to feel and look better.
**Ask first:** which parts (feel, tutorial, world fill, performance, code clean-up) and how far.
- **Juice:** screen shake, hit flashes, damage numbers, sound, small particle bursts. Prefer engine built-ins and vetted addons over custom code (standard rule 3).
  Juice makes a good loop feel great; it cannot rescue a bad one.
- **Polish:** skybox, fill the empty world, a short tutorial level (teach one mechanic per level).
- **Optimize:** triangle counts (bake leaves and grass to textures on planes), draw calls, frame rate on the weakest target machine; test expensive settings such as soft shadows.
- **Refactor:** a clean-up pass for readability: small functions, header comments, tunables as `@export`. Run `scripts/check_project.py`.
Exit: G1 passes, no new debug warnings, the earlier steps still work.
**Minecraft modpack:** the "optimize" part is the performance gates M-P1 to M-P4 on the user's reference rig (`PERF_BUDGET.md`), the "juice" part is audio, particles and feedback within the style bible and the audio provenance rule, and the "polish" part is an **art direction pass** (`references/minecraft-art-direction.md` sections 14 to 16: lineup, golden screenshots, art director review). Polish never loosens a budget or the contract.

## Module T: Playtest session
**Use when** the user wants real-player feedback or says the game "feels off". Claude cannot tell whether a game is fun; real players can.
**Ask first:** who will test (user, friends, strangers), how many, which part of the game.
1. Prepare a rough build and a short brief: what to try, how to report bugs. Keep it to the first few minutes of play.
2. Tell the user to **watch quietly**: where players get stuck is the data. Recording sessions helps.
3. Use 2-3 fresh players per round. Fix the biggest blocker, rebuild, test with new people.
4. Warning signs: boring after a few minutes, unclear goal, unclear rewards, difficulty spikes, tutorial too long.
5. Log in `_project/PLAYTEST_LOG.md`: what happened, what changed, what is next. Feed findings into `DECISIONS.md`.
Suggested moments: after the grey box, after polish, before handover. Offer, never force.
**Minecraft modpack:** the grey box is one content unit with plain blocks and the core loop before any art (for example one zone's streets, one tech tier's machines, one quest chapter); playtesters join a dedicated server (2 to 4 people), and capture frame times and spark reports alongside their notes. Recognition tests (two players name the area from a screenshot) belong here for packs with distinct areas. Log in `_project/PLAYTEST_LOG.md` as usual.

## Module A: Audit, remaster or remake an existing game
**Use when** the user already has a game in development (or finished) and wants to continue it, clean it up, improve parts of it, or reimagine it as the best version of **the author's own vision**.
**Never start on its own.** Ask first (Rule 0): where the project is and what state it is in. Then run the **Change / Keep interview** below *before* any deep audit or rewrite.
**Core idea: spend effort only on what changes.** A remake does not mean redoing everything. Parts that are already good are kept, frozen and not re-read, re-audited or rewritten. This saves tokens and context and preserves what works.

### Levels (the user's answer to Q1 decides; the audit may recommend, never override)
| Level | The user says | Meaning |
|---|---|---|
| **Full remake** | "change everything" | Re-conceive and rebuild around the vision; the old game is source material, not a blueprint. The user may still name a few things to keep. |
| **Partial remake (proper remaster)** | "change some things only" | Keep named parts as they are; remake or rebuild the rest, to the standard. |
| **Remaster** | "only improve certain things" | Everything stays; only the named parts get targeted improvement (cleaner code, better look, polish). |
| **Continue** | "keep going, tidy as we go" | Keep development going and refactor in small steps, one category at a time. |
All levels finish through the standard's phases for the parts that change, so those parts end up standard-compliant.

### Safety rules
- **Never edit the original in place.** First snapshot (git tag or copy). Work in a new branch or folder. Ask before deleting anything.
- Keep the game **runnable at every step** where possible; port one category at a time.
- Do not one-shot a rewrite. Phases with gates, as in the standard.
- **Frozen means frozen.** A KEEP item is not modified, restyled, "tidied" or re-audited unless the user reopens it. If a kept item blocks something, say so and ask.
- Existing assets with unknown licences: flag them, do not ship them silently (`CREDITS.md`).
- If the project is not Godot (Unity, Unreal, Three.js...): ask whether to stay in that engine (apply the folder, seam, gate and asset rules unchanged; scripts and templates are Godot-specific) or to port. The user decides; log it.
- If the project is an existing **Minecraft modpack or mod**: stay in it. Use `references/minecraft-modpack.md`; the Keep/Change ledger gains rows for custom mods, datapack content, resource-pack art, mods in `pack/`, worlds and configs. Never change the pinned Minecraft version, loader or registry names of kept content without an explicit decision (it is a port project: new branch, parity matrix), and re-run `check_modpack.py`, `check_palette.py` and `check_structures.py` as the audit.

### Steps
1. **Intake.** Ask for the project path or upload, engine and version, and what state it is in. Offer a quick or a thorough pass.
2. **Light inventory (cheap).** Folder tree, file counts and sizes, engine version, main scenes, asset folders. Do **not** open and read everything. The goal is only to know what exists so the questions in step 3 are concrete. Where possible use the user's own words and file names.
3. **Change / Keep interview (mandatory, thorough, one question at a time).** Fill `_project/KEEP_CHANGE.md` (`assets/templates/KEEP_CHANGE.md`) from the answers. Use the ask-user tool for choices, plain questions for names and reasons. Order:
   - **Q1: level.** "What do you want to change from the current version?" Everything (full remake) / some things only (partial remake, proper remaster) / only improve certain things (remaster) / keep going (continue). Restate it back.
   - **Q2: what to keep, area by area.** Walk through each area below, **one at a time**, and ask whether to keep, improve, rebuild or drop it, and **which items specifically** (ask for exact names: this mechanic, these models, that level, those animations). Accept folder or file paths, or "everything in X", and lists.
     Areas: mechanics; systems and logic (save, inventory, AI, scoring, spawning); models and characters; animations; game-flow phases (boot, menu, lobby, play, pause, results, game over) and the **transitions between them**; environments and levels; textures, materials, shaders; other assets (sound, music, UI art, VFX); UI, menus, HUD; networking; code structure; story, content, balance.
   - **Q3: why, for everything marked change.** For each IMPROVE or REBUILD item ask what is wrong and what "better" looks like, in the user's words (not the agent's guess). Offer an example or two to react to; do not ask open "why" five times in a row if the user has already said it.
   - **Q4: sanity check.** Read the ledger back as a short list: Keep (frozen) / Keep+adapt / Improve / Rebuild / Drop. Point out dependencies that conflict (e.g. "you keep the combat but rebuild the character models; the animations are tied to the old skeleton, so those need a decision"). The user confirms or corrects.
   - Let the user say "you decide" for an item: choose the option that keeps the most working code, mark it as an agent decision, log it in `DECISIONS.md`.
   - Do not ask about things they have already told you. One question per message, except the Q4 read-back.
4. **Targeted audit (spend tokens only where it changes).**
   - **KEEP items:** do not audit. Do a smoke check that they still run and record only **interface notes** (inputs, outputs, signals, files, dependencies) in the ledger so new code can plug in.
   - **KEEP+ADAPT items:** read only enough to wire them into the new structure.
   - **IMPROVE / REBUILD items:** audit properly against the standard (structure, code size and duplication, headers and `@export` tunables, look consistency, networking authority, edge cases, performance, licences) with evidence (file names, counts, screenshots). Run `scripts/check_project.py` as a report on the changing parts only.
   - Rate findings (blocker / major / minor) and write `_project/AUDIT.md`: factual and kind, the author made this.
   Run and observe the game once (G1 where possible) to see what works. If it cannot be run here, say so and ask the user for screenshots or a short description of the loop.
5. **Reference research (optional, user-chosen).** Offer once, in one sentence, after the audit: "Do you have inspiration games you want to learn from?" If the user declines, skip it. If they accept, run the **Reference research** procedure below, then carry the result into step 6.
6. **Vision recovery (scoped to what changes).** The goal is the author's vision for the parts being changed, combined with the reference notes from step 5 if they exist. Pre-fill `VISION_SPEC_TEMPLATE.md` only for those parts from what the project reveals, then run Module R3 (Path A, B or C, the user's choice), asking "what is the dream version of this part?" and "what would make you proud of it?". For a full remake do the whole template; for a partial remake or remaster only the sections that touch changed items. Kept items are written into the spec as "existing, unchanged".
   Output: `_project/VISION_SPEC.md` and a distilled `_project/GAME_VISION.md`.
7. **Confirm the path.** From the ledger, state the resulting level (it may differ from Q1: e.g. the user said "some things" but the list covers most of the game) with a rough effort estimate (small / medium / large), what is reused, what is rebuilt. The user confirms; log it in `DECISIONS.md`.
8. **Plan.** Migration plan mapped to the standard's phases, only for the parts that change. A **parity checklist**: every feature of the old game marked ported, kept as is, changed or cut (with reason). Get approval before building.
9. **Execute.** Run the standard's phases (Toolchain, Style, Skeleton, Vertical slice, Content, Hardening, Handover) for the changing parts, one category at a time, with gates and evidence at each step. Wire kept items in through their recorded interfaces. For Continue or Remaster, refactor in small steps (one category per step, G1 after each). Style note: new assets must match kept ones, or the lineup gate decides which side moves.
10. **Compare and sign off.** Old and new side by side (screenshots, the 30/60-second tests, the parity checklist, the vision checklist). List intentional changes, confirm kept items are untouched. Exit: the author confirms the result matches their vision.
Offer module T (playtest) and module P (polish) at the end as suggestions only.

### Reference research (optional part of module A; also usable inside module R1)
**Purpose:** know exactly what makes the user's inspiration games work, and what the user wants to take from them, so improvements are guided by **both the author's vision and the inspiration's**. Spend research only on what the user picked.
**Ask first (one question at a time):**
1. Which games inspire this one? (1 to 5; name them, or describe them if the user cannot remember the title.)
2. For each: **what do you want to take from it?** Offer the aspects as a checklist and let them pick: game loop, atmosphere, visual design and art direction, animations, impact and effects feel (hit stop, screen shake, particles, sound punch), audio, UI/UX, pacing and difficulty, progression, controls feel, onboarding, story, or anything else they name. Ask for specifics: "which moment, which mechanic, which scene?"
3. For each: **what do you NOT want** from it?
4. How deep: a quick read or a thorough teardown.
**Research (run the module R1 research loop, per reference and per chosen aspect):**
- Search the web for design analyses, postmortems, developer talks, reviews and community breakdowns. Prefer primary and well-regarded sources; paraphrase, keep quotes under a few words, never reproduce text, art, music or assets.
- For each chosen aspect, answer: **what does it do, and why does it work?** (the principle behind it: feedback timing, contrast, silhouette, restraint, anticipation, risk/reward, readability, rhythm). Note what the game *avoids* doing too.
- Where an aspect is visual or about feel, describe it in words and, if the user wants, compare against how the current project handles it, so the gap is concrete.
- If something cannot be verified, say so instead of guessing.
**Combine (the step that makes it useful):**
- For each aspect, state the principle in one line, mark it **TAKE / ADAPT / AVOID**, and write **how it would apply to this game** concretely (for example "hit stop of a few frames on heavy attacks, applied to our sword combat").
- Link each applied item to the changing rows in `_project/KEEP_CHANGE.md`; do not apply inspiration to items marked KEEP (frozen) unless the user reopens them.
- If an inspiration pulls against the author's vision, show both sides; **the user decides** and the author's vision wins by default; log it in `DECISIONS.md`.
- Do not clone: borrow principles, never characters, names, art, audio or level layouts.
**Output:** `_project/REFERENCE_NOTES.md` (`assets/templates/REFERENCE_NOTES.md`) with the per-reference tables and the "Combined direction" section. Read it back in a short summary; exit: the user confirms what is taken and how.

## Module B: Port your own game to Roblox
**Use when** the user has their own game (any engine) and wants a Roblox version, translated properly rather than copied line by line.
**Never start on its own.** Ask first (Rule 0). Full workflow, translation tables, add/remove/replace lists and sign-off are in `references/roblox-port.md`; the engine rules are in `references/roblox.md`.
Outline: ask what "perfect" means and who plays it; cheap inventory of the source; a parity matrix (KEEP / ADAPT / ADD / REPLACE / REMOVE with reasons, filled with the user, one question at a time); Roblox design decisions; toolchain and `scaffold_roblox.py`; asset conversion to Roblox budgets; port system by system with gates (R-G1 to R-G5); the Roblox layer (server authority, data saving, mobile controls); platform QA; a side-by-side comparison and `ROBLOX_DIFFERENCES.md` (what was added, removed, replaced and why). Use the Keep/Change ledger (module A) to freeze what must stay identical. Only the user's own game; never someone else's IP.

## What Claude is good and bad at
- **Good:** code, character controllers, game systems, save systems, menu logic, bug fixing, scripts and tooling, refactors.
- **Bad:** level design, music, art, and deciding whether something is fun.
Plan around the weak spots with CC0 packs (standard rule 6), generation tools the user agrees to, and real players (module T).
