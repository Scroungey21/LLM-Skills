---
name: game-builder
description: Build complete, playable, human-readable games with an AI agent using one fixed architecture, one code style, a vetted free toolchain ($0 budget), and a per-genre playbook. Use this skill whenever the user wants to make, prototype, extend, vibe-code, review or structure a game of ANY type (party/co-op "friendslop", platformer, shooter, racing, puzzle, strategy, survival, visual novel, arcade), solo or multiplayer, 2D or 3D, with Godot, Unity or Unreal Engine 5, Blender MCP, MCP servers and agent skills for game engines, free CC0 assets, room-code or peer-to-peer multiplayer, proximity voice chat, a style bible, game vision doc, folder architecture, asset pipeline or QA checklist. Trigger even on loose requests like "make me a game", "I want to play with friends", "help me structure my Godot project", or "turn this game idea into something playable". Levels are authored scenes and models, never built by script; code is minimal by default.
---

# Game Builder

One standard for building games with an agent so the result is **fun, simple, consistent, and readable by a human who does not
know the engine**. Default engine: Godot 4 with GDScript. The principles are engine-neutral and `references/engines.md` maps them onto **Unity** and **Unreal Engine 5**; the runnable scripts and code templates are Godot-specific (scaffold and checker also work for Unity/Unreal folders and docs).

## Why these rules exist
Agent-built games fail in predictable ways, and each rule below answers one:
- The agent **guesses the game** -> a vision doc must exist first.
- It **over-builds** (abstractions, many documents, many tools) -> the minimal-code ladder, three seams, one measured finding that a heavy process ranked
  last on play quality against a one-page brief.
- It **builds levels in code** (a script makes every wall) -> nobody can open, see or edit them -> environments are authored scenes and models.
- Assets from different sources **clash** -> one palette, one shader, a lineup gate.
- It declares victory after a **parse check** -> gates that require running the game and seeing it.
- It ignores what **players actually do** (disconnect, spam, fall out of the world) -> edge-case lists per genre.
- It **re-researches tools** every session -> research once, pin it.

## Step 0: Classify the game (ask only what is missing)
Collect these answers (the first five are expensive to reverse). If the user's message does not give one, ask **only** for the missing ones, offering 2-3 options with
a recommendation (use the ask-user tool if available).

| # | Question | Decides | Read |
|---|---|---|---|
| 1 | **Game type**: party-coop / platformer / shooter / racing / puzzle / strategy / survival / narrative / arcade (or hybrid) | Folders, feel rules, edge cases, scope cap | `references/genres.md` (that section only) |
| 2 | **Players**: single / local / LAN / online rooms / web | Networking mode | `references/networking.md` |
| 3 | **Look**: 2D or 3D, and style (recommend low-poly flat for 3D) | Style bible, asset pipeline | `references/assets.md` |
| 4 | **Platform**: PC / web / mobile | Renderer, input, budgets | `references/genres.md` cross-cutting table |
| 5 | **Engine**: Godot (default) / Unity / Unreal | Toolchain, vocabulary, scripts available | `references/engines.md`, then `references/tools-<engine>.md` |

These four are **expensive to reverse**. Everything else (colors, key bindings, timers, prop placement) is **cheap**: decide it
yourself and log it in `_project/DECISIONS.md`. Never ask a question the user already answered, and never ask more than three at once.

## Workflow: phases with exit gates
Do not start a phase before the previous gate passes. Keep each phase small.

1. **Intake.** Fill `_project/GAME_VISION.md` from the user's answers. Exit: no `<<FILL>>` left in it; 30-second and 60-second tests written.
2. **Toolchain.** Read `references/toolchain.md` and the `tools-<engine>.md` for the chosen engine, verify the latest stable engine version and tool status, write `_project/TOOLCHAIN.md`.
   Install ONE editor-control MCP for the engine, Blender MCP, and the `awesome-gamedev-agent-skills` bundle for the engine. Decide voice chat now if the game needs it. Other approved resources (Terrain3D, a second skill collection, open-source engine libraries) are in `references/resources.md`: read it, install nothing without the user's yes. Exit: versions pinned, free-tier limits recorded, $0 confirmed.
3. **Style.** Fill `_project/STYLE_BIBLE.md`, create the shared palette, shader, and `_project/lineup.tscn`. Exit: a screenshot of the lineup in `_project/evidence/`.
4. **Skeleton.** Run `python scripts/scaffold.py --name ... --type ... --net ... --path ... [--engine godot|unity|unreal]` (Unity/Unreal: create the project in the engine first, scaffold inside it). It also installs the nine agents into `.claude/agents/`. Build menu, (room), an empty level, and for networked games
   two instances connected. Exit: **G1** (`scripts/gate_boot.sh`), plus **G4** (`scripts/net_test.sh`) if networked.
5. **Vertical slice.** One level (a saved scene or model, never a script), one full loop, fully playable (and networked if applicable). Exit: **G2** screenshot, **G3** tests for rules, 30/60-second tests pass.
6. **Content.** Add one category at a time (new shop, enemy, track...). Each addition: lineup gate, `CREDITS.md` row, `ARCHITECTURE.md` row. Exit per addition: G1.
7. **Hardening.** Edge-case pass from `references/qa.md` and the genre list, performance pass, `scripts/check_project.py` with no errors. Exit: **G5**.
8. **Handover.** README, `ARCHITECTURE.md` "where do I find X" table and "how do I add a new..." recipes, header comments everywhere. Exit: release checklist in `references/qa.md`.

Show the user a short status after each phase (what works, what you decided, anything you need from them). Do not narrate every step.

## Non-negotiables (details in `references/standard.md`)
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

## Tools and scripts
- `scripts/scaffold.py` creates the folder tree, docs and agents for any engine; for Godot also autoloads, a booting main menu, and (if networked) the tested `net.gd` and smoke test.
- `scripts/check_project.py <project>` enforces headers, documented folders, the credits ledger (and the autoload cap for Godot); it flags levels built by script and warns about very long files and functions. Auto-detects Godot, Unity, Unreal.
- `scripts/gate_boot.sh <project>` = G1 and `scripts/net_test.sh <project>` = G4 (Godot only; Unity/Unreal commands are in their tools files). Set `GODOT=/path/to/godot` if it is not on PATH.
- Templates in `assets/templates/`: project docs, `net_enet.gd`, `net_smoke.gd`, `events.gd`, `state.gd`, `toon.gdshader`.
- If you are not in an environment with Godot installed (e.g. plain chat), produce the docs, structure, scripts and instructions, state clearly that gates G1-G4
  were not run, and tell the user how to run them.

## Reference index (read only what the task needs)
| File | Read when |
|---|---|
| `references/standard.md` | Always, once per project: the full cleaned rule set with examples, including how contradictions were resolved |
| `references/genres.md` | Step 0 and every time scope or feel is in doubt: only the matching section |
| `references/networking.md` | Any game with more than one player |
| `references/architecture.md` | Laying out or growing the folder tree, explaining it to a reviewer |
| `references/assets.md` | Choosing a style, adding any model/sound/texture, using Blender MCP |
| `references/qa.md` | Running gates, writing tests, edge-case pass, release |
| `references/toolchain.md` | Phase 2: index and rules for adopting tools |
| `references/tools-godot.md`, `tools-unity.md`, `tools-unreal.md` | Phase 2 and whenever a tool question comes up: MCP servers, skills per phase, terrain and environment tools, networking, voice, testing, release, verdicts |
| `references/tools-general.md` | Blender MCP, asset sources and licenses, skill catalogs, agent lists, rejected tools |
| `references/resources.md` | Phase 2, or when the game needs terrain, VFX, voxels, a noise or physics library, or more agent skills: Terrain3D, ten open-source libraries with verdicts, two skill collections (sizes, licences, install). Nothing is installed without the user's yes |
| `references/opengame.md` | Designing or reviewing any screen, or when opengame.io comes up: the Game UI Database, its API, filters and licence |
| `references/engines.md` | Choosing an engine; mapping the standard onto Unity and Unreal |
| `references/agents.md` | Delegating steps to the nine custom agents (copied to `.claude/agents/` by the scaffold) |

## When the user's request conflicts with the standard
The user's explicit design choice wins; the standard wins on structure and process. If the user wants something that breaks a rule (e.g. a fourth autoload,
paid hosting, Unity, a level built by script), state the cost in one sentence, offer the compliant alternative, and follow their decision. Log it in `DECISIONS.md`.
