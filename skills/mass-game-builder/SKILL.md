---
name: mass-game-builder
description: Guided, question-first game building. It asks what job to run, proposes answers, then loads only that path - build a game (Godot, Unity, Unreal, web) with game-builder's method, Roblox (Luau, Rojo), Minecraft modpacks (NeoForge), research and pitch ideas, spec a vision, polish, playtest, audit, remaster, remake or port, tune sounds by ear in a sound lab with the live game beside the mixer, and rewrite game text in plain human words. Use for loose requests like "make me a game", "make a Minecraft modpack", "make a Roblox game", "help me figure out my game", "remake my game", "port it to Roblox", "unslop the text", or whenever the user wants to be walked through the choices. For a direct fix or build with an already clear brief in Godot, Unity or Unreal, game-builder is enough.
---

# Mass Game Builder

game-builder's build method, plus a guided question system, two more platforms (Roblox, Minecraft modpacks) and optional job modules.

**The one rule about this skill itself: load only your path.** Pick the job and platform, open the files in that row, ignore the rest. Reading other platforms' files mixes their rules into yours.

## Optional Meshy modules

For complex vehicles and interiors, consider a matched studio view to spot panel breaks, bad UVs and over-glossy trim. For large worlds, compare modular seams, instancing and LODs along a playable route. For layered effects, check silhouette, cue timing, overdraw and GPU cost. See [the optional workflow guide](references/meshy-optional.md) for module names, trade-offs and native alternatives. The local Meshy/INDEX.md links the full catalog. Use only a relevant module if available. Both the builder and its normal workflow work without Meshy. No install or account is required.

## Rule 0: ask first, starting from what you already know
Before doing work, confirm **what job** and **how involved** the user wants to be, as `references/question-system.md` describes: if their message already says it, show your read-back with one tap to go; if it does not, ask. Never make them repeat themselves.

**"Unslop the text" needs no questions.** When the user says this, or says the game's words sound like AI or marketing, read `sub-skills/text-unslop.md` and follow it, "In a game or app" included.

## 1. Pick the platform

| Platform | Read | Do not open |
|---|---|---|
| **Godot (default), Unity, Unreal, web** | `references/build-method.md`, then only what its tables name | `roblox*.md`, `minecraft*.md` |
| **Roblox** | `references/roblox.md`; from `standard.md` only sections 2, 11 and 13 | `minecraft*.md`, engine `tools-*.md` |
| **Minecraft modpack or mod** | `references/platform-minecraft.md` and the files it names for the job | `roblox*.md`, engine `tools-*.md` |

## 2. Pick the job

| Job | Read |
|---|---|
| Build a game (default) | the platform row above |
| Reconstruct a real place or match a field reference | `references/real-places.md` and the selected platform. Keep real street anchors fixed. |
| Evaluate a saved example, tool or developer video handoff | `references/game-sources.md` for the relevant row. The optional `youtube-game-marketing` handoff also works as plain capture notes. |
| Research a game the user likes, pitch ideas, spec the vision | `references/optional-modules.md`, module R |
| Step-by-step build loop | module L |
| Juice and polish | module P |
| Playtest session | module T |
| Audit, remaster or remake | module A |
| Port their own game to Roblox | module B, then `references/roblox-port.md` and `references/roblox.md` |
| Minecraft spikes, art direction pass, quality gate | `references/platform-minecraft.md` |
| Review, QA, hardening, handover | `references/qa.md` |
| Unslop the game's text, or any wording a player reads | `sub-skills/text-unslop.md` |
| Make the store pages (Steam, itch.io, event forms) | `references/store-page.md` |
| Choose or tune sounds by ear (mix board and live game; own files, extra layers; surroundings, loudness balance, whole-game effects) | `references/sound-mixing.md`, `references/audio.md` |
| Tools and toolchain | `references/toolchain.md`, then the one `tools-<engine>.md`; `references/tool-addendum.md`; `references/external-skills.md` only for third-party skills |

Modules run only when the user picked them. You may suggest one, once, in one sentence, when it clearly helps. A module writes its results into `_project/` so documents never drift.

## 3. Where quality comes from
Most weak results are missing direction, not missing code. **Before** the matching work, read the reference and follow it:

| Before you touch | Read |
|---|---|
| Any model, texture, shader, light, colour | `references/art-direction.md`, `references/assets.md`. No house style: the user's look is the law |
| Movement, animation, grabbing, carrying | `references/motion-and-interaction.md`, `references/clipping.md` |
| HUD, menus, any screen, camera | `references/ui-and-camera.md` |
| Any sound | Ask first where the sounds come from: code, CC0 or a mix, and which leads (`references/audio.md` section 1). `references/audio.md`, and `references/sound-mixing.md`: every game with sound gets the sound lab from its first playable slice. The mixer must give the developer full, separate control over every audio number and switch, the game's own included |
| Any words a player reads | `sub-skills/text-unslop.md` |
| A store page, banners, screenshots, trailers, GIFs, the store description | `references/store-page.md`: page concepts with several variants per category, a title-first banner and a description of what the player does |
| Calling something done | `references/qa.md`, `references/quality-gates.md`, `references/performance.md` |

These apply to every platform in spirit; engine-specific steps in them are for Godot, Unity and Unreal.

## Always true
- A vision exists before building (`_project/GAME_VISION.md`); the agent never guesses the game.
- Games are built in small run-and-look phases. If the user wants a one-shot build, state the cost once, then follow their choice and log it.
- "Done" means run and seen, with evidence. A parse check is not a run. Name every gate you could not run.
- $0 unless the user agrees an exception. Licences logged the moment an asset enters.
- The user's explicit choice wins over any rule here: say the cost in one sentence, offer the compliant alternative, log it.

## Tools and scripts
| For | Scripts |
|---|---|
| Godot, Unity, Unreal | `scripts/scaffold.py`, `check_project.py`, `gate_boot.sh`, `net_test.sh`; on Windows `gate.ps1`, `net_test.ps1` |
| Roblox | `scripts/scaffold_roblox.py`, `check_roblox.py` |
| Minecraft | listed in `references/platform-minecraft.md` |
| Sound lab, any platform: build the board, open it with the game (the game plays its own sounds and takes each change live), bake the saved mix | `scripts/make_mix_board.py`, `scripts/sound_lab.py`, `scripts/apply_mix.py` (`--unity`, `--minecraft MODID`). The sound player is written: Godot `assets/templates/sound_player.gd`, `sound_lab.gd`, `sound_space.gd` (surroundings, balance, every setting); Unity `assets/templates/unity/`; Unreal `assets/templates/unreal/` |
| Keeping this skill current | `scripts/sync_from_game_builder.py` (`--check` first) |

Without the engine available, produce the files, say which gates were not run, and give the exact commands.
