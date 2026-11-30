---
name: mass-game-builder
description: Master game-building skill. Builds complete, playable, human-readable games with an AI agent using one fixed architecture, one code style, a vetted free toolchain ($0) and a per-genre playbook (the game-builder way), PLUS optional user-requested modules - research with idea pitching and questions-based vision speccing, a step-by-step build loop, juice and polish, playtesting, audit/remaster/remake of an existing game, and extended tool references (Godot MCP, Blender MCP, Tripo). Use whenever the user wants to make, prototype, extend, review, polish or playtest a game of ANY type, 2D or 3D, solo or multiplayer, especially with Godot or Blender; and for loose requests like "make me a game", "research a game idea", "write the vision for my game", "my game is a mess, fix or remake it", "add juice". The agent ALWAYS asks the user which job to run and how, before starting. Levels are authored scenes and models, never built by script; code is minimal by default.
---

# Mass Game Builder

The **master** game skill. Its backbone is the game-builder method: one standard for building games with an agent so the result is
**fun, simple, consistent, and readable by a human who does not know the engine**. Default engine: Godot 4 with GDScript.
Principles are engine-neutral; the scripts and templates are Godot-specific.

On top of that backbone sit **optional modules** (research and vision speccing, build loop, juice and polish, playtesting, audit/remaster/remake, extended tools).
**Modules never start on their own.** The user chooses them. The standard below is always the way of thinking.

This skill does not replace `game-builder`; it extends it. Everything under "The standard" is game-builder's, kept in sync with it.

## Rule 0: Always ask what job to run, and how (mandatory)
At the start of every session, and again each time a job finishes, **ask the user** what to do next before doing anything.
Use the ask-user tool if available (2-4 short options, one recommended); otherwise ask in plain text. Never ask more than three questions at once, and never ask what the user already answered.

Step A, pick the **job** (offer only what fits the situation):

| Option | What it is | Where it lives |
|---|---|---|
| Build the game the standard way (default) | The phased workflow below, Intake to Handover | This file |
| Research a game idea | Study a game the user likes, pitch 3-5 ideas to choose from, then optionally spec the full vision (filled markdown template or one-question-at-a-time interview) | `references/optional-modules.md` module R |
| Step-by-step build loop | Small task, run it, show evidence, ask, repeat | module L |
| Juice and polish | Game feel, tutorial level, empty-world fill, optimization | module P |
| Playtest session | Brief, watch, log, fix the biggest blocker | module T |
| Audit / remaster / remake | Take an existing game: first ask what to change and what to keep (full remake, partial remake, remaster, continue), audit only what changes, optionally research inspiration games, recover the author's vision, then rebuild or improve | module A |
| Tools and toolchain | Install, check or compare engine, MCPs, asset generators | `references/tool-addendum.md` + `references/toolchain.md` |
| Review / QA / hardening / handover | Edge cases, gates, README | `references/qa.md` |

Step B, pick **how** for the chosen job: how deep (quick pass or thorough), how much the user wants to be involved
(approve every step, approve per phase, or only check at gates), and anything the user wants avoided or included.
Cheap details (colors, key bindings, timers) are not questions: decide them, log them in `_project/DECISIONS.md`.

Hard rules for modules:
- A module runs only if the user picked it or explicitly asked for it. Never insert research, vision speccing, the loop, polish passes, playtests or audits unprompted. Vision speccing (R3) is itself a separate choice offered at the end of research.
- You may **suggest** one module once, in one sentence, when it clearly helps (for example "the mechanic is built; want a playtest session before more content?"). If the user declines, do not repeat the suggestion in that session.
- A module's outputs go into the standard's files (`GAME_VISION.md`, `DECISIONS.md`, `_project/evidence/`), so the two never drift apart.
- If a module's advice conflicts with the standard, the standard wins on structure and process; the user's explicit choice wins over both (state the cost in one sentence, offer the compliant alternative, follow their decision, log it).

## The standard (game-builder core)

### Why these rules exist
Agent-built games fail in predictable ways, and each rule below answers one:
- The agent **guesses the game** -> a vision doc must exist first.
- It **over-builds** (abstractions, many documents, many tools) -> the minimal-code ladder, three seams, one measured finding that a heavy process ranked
  last on play quality against a one-page brief.
- It **builds levels in code** (a script makes every wall) -> nobody can open, see or edit them -> environments are authored scenes and models.
- Assets from different sources **clash** -> one palette, one shader, a lineup gate.
- It declares victory after a **parse check** -> gates that require running the game and seeing it.
- It ignores what **players actually do** (disconnect, spam, fall out of the world) -> edge-case lists per genre.
- It **re-researches tools** every session -> research once, pin it.

### Step 0: Classify the game (ask only what is missing)
Collect these four answers. If the user's message does not give one, ask **only** for the missing ones, offering 2-3 options with
a recommendation (use the ask-user tool if available). This is part of Rule 0, not extra to it.

| # | Question | Decides | Read |
|---|---|---|---|
| 1 | **Game type**: party-coop / platformer / shooter / racing / puzzle / strategy / survival / narrative / arcade (or hybrid) | Folders, feel rules, edge cases, scope cap | `references/genres.md` (that section only) |
| 2 | **Players**: single / local / LAN / online rooms / web | Networking mode | `references/networking.md` |
| 3 | **Look**: 2D or 3D, and style (recommend low-poly flat for 3D) | Style bible, asset pipeline | `references/assets.md` |
| 4 | **Platform**: PC / web / mobile | Renderer, input, budgets | `references/genres.md` cross-cutting table |

These four are **expensive to reverse**. Everything else is **cheap**: decide it yourself and log it in `_project/DECISIONS.md`.

### Workflow: phases with exit gates
Do not start a phase before the previous gate passes. Keep each phase small. Per Rule 0, confirm with the user which phase to run
and how closely they want to follow it.

1. **Intake.** Fill `_project/GAME_VISION.md` from the user's answers (or from module R's output / `VISION_SPEC.md` if they ran it; the one-pager stays short, the spec is the long reference). Exit: no `<<FILL>>` left; 30-second and 60-second tests written.
2. **Toolchain.** Read `references/toolchain.md` and `references/tool-addendum.md`, verify the latest stable engine version and tool status, write `_project/TOOLCHAIN.md`.
   Install the Godot MCP and Blender MCP if the user has not. Other approved resources (Terrain3D, two skill collections, open-source engine libraries) are in `references/resources.md`: read it, install nothing without the user's yes. Exit: versions pinned, $0 confirmed (or an agreed exception logged).
3. **Style.** Fill `_project/STYLE_BIBLE.md`, create the shared palette, shader, and `_project/lineup.tscn`. Exit: a screenshot of the lineup in `_project/evidence/`.
4. **Skeleton.** Run `python scripts/scaffold.py --name ... --type ... --net ... --path ...`. Build menu, (room), an empty level, and for networked games
   two instances connected. Exit: **G1** (`scripts/gate_boot.sh`), plus **G4** (`scripts/net_test.sh`) if networked.
5. **Vertical slice.** One level (a saved scene or model, never a script), one full loop, fully playable (and networked if applicable). Exit: **G2** screenshot, **G3** tests for rules, 30/60-second tests pass.
6. **Content.** Add one category at a time (new shop, enemy, track...). Each addition: lineup gate, `CREDITS.md` row, `ARCHITECTURE.md` row. Exit per addition: G1.
7. **Hardening.** Edge-case pass from `references/qa.md` and the genre list, performance pass, `scripts/check_project.py` with no errors. Exit: **G5**.
8. **Handover.** README, `ARCHITECTURE.md` "where do I find X" table and "how do I add a new..." recipes, header comments everywhere. Exit: release checklist in `references/qa.md`.

Show the user a short status after each phase (what works, what you decided, anything you need from them), then ask the Rule 0 question again. Do not narrate every step.

### Non-negotiables (details in `references/standard.md`)
1. **Folder by category, self-contained.** Scene, script and models of a category live together. `ARCHITECTURE.md` always matches the tree.
2. **One compact script per category** (`shop1objs.gd`, `vehicles.gd`). Abstraction only at three seams: `Net`, `State`, `Events` (max 3 autoloads).
   Repetitive logic stays repeated, with a comment naming its siblings. Promote to a seam only after the same fix lands in three siblings.
3. **Minimal code, by default.** The ladder: engine built-in, then extend what exists, then one vetted dependency, then short custom code. Fewest files, functions and indirections: one file until it hurts, a function only when reused or too long to read straight down, no tape (wrappers, flags, delays, swallowed errors), plain names, shallow nesting, a header comment (WHAT / TALKS TO / EDIT HERE) on every script, tunables named at the top (`@export`), no golfing. A feature whose nature demands otherwise says why in its DECISIONS row. Details: `references/standard.md` section 8.
4. **Environments are authored, never built by script.** Every level, room, layout and fixed place is made in Blender or with the engine's own environment tools (Godot: saved `.tscn` scenes, instanced sub-scenes, GridMap, Terrain3D, CSG for blockout only. Unity: scenes, prefabs, Terrain, ProBuilder, Tilemaps). A procedural level is scene generation: a generator places authored scenes or prefabs, and never builds walls, floors or props node by node in code. A real exception needs a DECISIONS row. What the game shows, the editor shows. Details: `references/standard.md` section 6.
5. **One look.** Palette + shader + lineup gate. Nothing enters the game that does not fit.
6. **$0.** No paid services, servers or assets. If something cannot be done free, say so and offer the nearest free alternative.
7. **Licenses.** CC0 first. Every external asset has a `CREDITS.md` row the moment it enters the repo.
8. **Edge cases first-class.** Write down what a clumsy, hostile or unlucky player can do, then handle it.
9. **Evidence over claims.** "Done" means gates passed and the game was seen running. A parse check is not a run.
10. **Host-authoritative multiplayer**, all in `network/net.gd`, using the tested template.
11. **Never one-shot the game.** Work in small, run-and-look steps (the phases above already enforce this). If the user explicitly wants a large
    one-shot build, state the cost in one sentence (broken menus, objects in the wrong place, nothing verified), offer the phased alternative, follow their decision, log it.

### Tools and scripts
- `scripts/scaffold.py` creates the folder tree, docs, autoloads, a booting main menu, and (if networked) the tested `net.gd` and smoke test.
- `scripts/check_project.py <project>` enforces headers, the autoload cap, documented folders and the credits ledger; it flags levels built by script and warns about very long files and functions.
- `scripts/gate_boot.sh <project>` = G1. `scripts/net_test.sh <project>` = G4. Set `GODOT=/path/to/godot` if it is not on PATH.
- Templates in `assets/templates/`: project docs, `net_enet.gd`, `net_smoke.gd`, `events.gd`, `state.gd`, `toon.gdshader`, and `VISION_SPEC_TEMPLATE.md` (the detailed questionnaire for module R3 and module A) `KEEP_CHANGE.md` (module A's keep/change ledger) and `REFERENCE_NOTES.md` (module A's optional reference research); none are copied by the scaffold, the modules copy them when asked.
- If you are not in an environment with Godot installed (e.g. plain chat), produce the docs, structure, scripts and instructions, state clearly that gates G1-G4
  were not run, and tell the user how to run them.

### Reference index (read only what the task needs)
| File | Read when |
|---|---|
| `references/standard.md` | Always, once per project: the full cleaned rule set with examples |
| `references/genres.md` | Step 0 and every time scope or feel is in doubt: only the matching section |
| `references/networking.md` | Any game with more than one player |
| `references/architecture.md` | Laying out or growing the folder tree, explaining it to a reviewer |
| `references/assets.md` | Choosing a style, adding any model/sound/texture, using Blender MCP |
| `references/qa.md` | Running gates, writing tests, edge-case pass, release |
| `references/toolchain.md` | Phase 2, or when a tool question comes up (verdicts and install commands) |
| `references/tool-addendum.md` | Newer tool details: Godot MCP variants, Blender MCP rename, Tripo and other generators, Claude Code notes. Read with `toolchain.md` |
| `references/resources.md` | Phase 2, or when the game needs terrain, VFX, voxels, a noise or physics library, or more agent skills: Terrain3D, ten open-source libraries with verdicts, two skill collections (sizes, licences, install). Nothing is installed without the user's yes |
| `references/optional-modules.md` | Only when the user picks module R, L, P, T or A |

## When the user's request conflicts with the standard
The user's explicit design choice wins; the standard wins on structure and process. If the user wants something that breaks a rule (e.g. a fourth autoload,
paid hosting, Unity, a paid asset generator, a level built by script), state the cost in one sentence, offer the compliant alternative, and follow their decision. Log it in `DECISIONS.md`.
