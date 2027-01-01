# Resources for future use (checked 28 November 2026)

Read this when a game needs terrain, VFX, voxels, a physics, noise or animation library, or more agent skills. It lists approved resources, what each is, its licence, when to use it and when to skip it.

**Rules for everything below**
- **Nothing is downloaded, vendored or installed without the user's yes.** Say the name, the source and the size, then wait.
- **$0.** Anything paid is flagged **PAID** and stays off unless the user accepts a logged exception.
- **Pin a release tag** in `_project/TOOLCHAIN.md`, and add a `CREDITS.md` row when files enter the repo.
- **Integrate only what the project needs.** Give the agent the relevant docs for that one system, not the whole list. (This is the advice of the thread the ten libraries below come from.)
- **The standard wins.** A resource that builds levels, terrain or meshes in code does not override "environments are authored by default" (`standard.md` section 6). Using it for geometry built in code needs a DECISIONS row.
- Stars, versions and sizes drift: re-check the facts you rely on before pinning.

## Contents
1. Terrain: Terrain3D
2. Ten open-source repos (from an X thread)
3. Skill collection: awesome-gamedev-agent-skills
4. Skill collection: scenario-labs/skills
5. What to vendor first

## 1. Terrain: Terrain3D (Godot)

`github.com/TokisanGames/Terrain3D`. MIT. About 4.9k stars. **v1.1.0-stable (2026-10-30) supports Godot 4.5 to 4.8+.** Docs: `terrain3d.readthedocs.io`.
- **What.** A C++ GDExtension terrain system for Godot 4 that works with official engine builds, scriptable from GDScript or C#. Sculpt, paint textures, colours and wetness, and cut holes in the editor. Regions from 64 x 64 m up to 65.5 x 65.5 km, up to 32 textures, up to 10 mesh LODs, foliage instancing with LODs, heightmap import (Gaea, World Creator, World Machine, Unity, Unreal, any tool that exports a heightmap). Windows, Linux, macOS; experimental web and mobile.
- **Why it fits the rules.** The terrain is edited in the editor and saved as region data: an authored environment, not a script.
- **Use when** the game has open outdoor ground (hills, islands, a valley). **Skip when** the game is indoor, modular or flat (use Blender models, `GridMap` or saved scenes), 2D, or not Godot. For Unity use its own Terrain; for Unreal use Landscape.
- **Install.** Godot's AssetLib tab ("Terrain3D"), or the `Terrain3D_v1.1.0-stable.zip` release asset unzipped into `addons/`. Follow the "Installation & Upgrade" page. Pin the tag, commit the addon, add a `CREDITS.md` row (MIT credit line).
- **If noise decides the height,** bake a heightmap offline (Blender, Gaea, FastNoise2's tool) and import it. Do not run noise in a script at load time to build ground.

## 2. Ten open-source repos (from an X thread)

Source: a thread by `@rosemoni18` (x.com/rosemoni18/status/2124998123210891290) listing ten open-source repos for game development with AI agents. The post is behind a login wall, so only its list and its advice (give the agent the docs and integrate only the systems the project needs) are used; every fact below comes from each repo, via the GitHub API.

**The honest summary.** For most Godot or Unity games, several of these are for **custom engines only**. Godot 4.4+ already ships **Jolt** (selectable in 4.4, the default for new 3D projects since 4.6), bakes navigation meshes with a vendored **Recast** copy, and its importer already uses **meshoptimizer** to generate mesh LODs. Godot also has a built-in noise class (`FastNoiseLite`). Only Terrain3D, Material Maker, Effekseer and Voxel Tools are things you would add to a Godot project, and each only when the game needs it.

| Repo | What it is | Licence | Engine fit | Use when | Skip when | Install |
|---|---|---|---|---|---|---|
| **Terrain3D** (`TokisanGames/Terrain3D`) | Editable terrain for Godot 4 (section 1) | MIT | Godot only | Open outdoor terrain | Indoor or modular levels | AssetLib or release zip into `addons/` |
| **JoltPhysics** (`jrouwe/JoltPhysics`) | Multi-core rigid body physics and collision library in C++. v5.7.0, about 12.5k stars | MIT | **Built into Godot 4.4+** (vendored copy). Unity and Unreal ship their own physics | Never add it by hand to Godot: pick it in Project Settings > Physics > 3D. Directly only for a custom engine or a C++ extension that needs the raw library | Any Godot, Unity or Unreal game | Nothing to install in Godot |
| **Material Maker** (`RodZill4/material-maker`) | Procedural texture authoring and 3D model painting tool, built on Godot. v1.8 (2026-10-25), standalone downloads for Windows, Linux, macOS | MIT | Any engine (exports image maps and materials; check its export menu for your engine) | A game whose style bible allows tiling textures or painted models | A project whose approved finish uses only palette swatches (`assets.md` section 2). Only with a style-bible change logged in DECISIONS | Download the release zip and unzip. No engine install. Textures made with it are own-made assets: log them in `CREDITS.md` |
| **Effekseer** (`effekseer/Effekseer`) | Particle and effects editor with runtimes. Build 1808 (2026-10-30) | MIT (the tool and the runtime licence files all read MIT) | Godot (community plugin `effekseer/EffekseerForGodot4`, MIT, about 120 stars, small), Unity (`EffekseerForUnity`, MIT), Unreal (`EffekseerForUE`, MIT) | A big library of authored 3D or 2D effects that artists make in an editor | Simple effects: Godot's `GPUParticles`, Unity's VFX Graph or Particle System and Unreal's Niagara already cover them | Editor from the GitHub release; engine plugin from its own repo release; pin both |
| **Voxel Tools** (`Zylann/godot_voxel`) | Voxel terrain, caves, digging and building for Godot. v1.7 (2026-08-20), built on the Godot 4.7 branch | MIT | Godot only. Its releases are **custom Godot engine builds** (editor and export templates); a GDExtension build also exists | A voxel or destructible-terrain game (diggable ground, block building) | Any normal level. A voxel world is generated geometry, so it needs a DECISIONS row under `standard.md` section 6 | Use its engine build or its extension build; read its docs first, pin the release |
| **Recast Navigation** (`recastnavigation/recastnavigation`) | Navigation-mesh generation and pathfinding C++ toolset. v1.6.0 (2023), still maintained | zlib | **Godot already bakes navmeshes with a vendored Recast** (only the `Recast/` folder; its pathfinding is Godot's own). Unreal's navigation is Recast-based. Unity has its AI Navigation package | Only a custom engine, or a server-side tool outside the engine | Any Godot, Unity or Unreal game: use `NavigationRegion3D` / `NavMeshSurface` / `NavMeshBoundsVolume` | Nothing to install |
| **ozz-animation** (`guillaumeblanc/ozz-animation`) | C++ skeletal animation runtime and offline toolset (sampling, blending, skinning). 0.17.0 (2026-08-01) | MIT (its `LICENSE.md` says MIT; the GitHub API shows "other") | Custom C++ engines | A custom engine that needs a fast animation runtime | Godot, Unity and Unreal all have `AnimationPlayer`/`AnimationTree`, Animator or Anim Blueprints | Nothing to install in a normal engine |
| **The Forge** (`ConfettiFX/The-Forge`) | Cross-platform C++ rendering framework (Windows, consoles, mobile, ray tracing). Tag v1.63, still pushed 2026 | Apache-2.0 (check the licences of its bundled third-party parts before shipping) | Custom engines only | You are writing your own engine renderer | Godot, Unity, Unreal: not for them | Not applicable |
| **meshoptimizer** (`zeux/meshoptimizer`) | Mesh optimisation library: simplification, LOD generation, vertex cache and compression, plus the `gltfpack` tool. v1.3 (2026-09-25) | MIT | **Godot's importer already uses it** (vendored v1.3) to make mesh LODs for imported glTF, `.blend` and FBX scenes; Godot's docs warn the result is not perfect, mostly on skinned meshes. three.js loads Meshopt-compressed glTF | Shrinking `.glb` files for a web build with `gltfpack` (test that the target engine or loader reads the result); a custom pipeline | Normal Godot LODs: leave the import setting on | `gltfpack` and the library are in the repo and its releases; pin the tag |
| **FastNoise2** (`Auburn/FastNoise2`) | Fast SIMD noise generation library and node-graph tool in C++. v1.1.1 (2026-02-24) | MIT | Custom C++ engines or a C++ GDExtension. **Godot has `FastNoiseLite` built in**; Unity has `Mathf.PerlinNoise` and `Unity.Mathematics` noise | Very heavy noise (voxel chunks, huge heightmaps) in native code; or its node-graph noise tool to bake a heightmap offline | Anything `FastNoiseLite` can do. Never to build level geometry at load time | Build from source or use a release; rarely worth it |

**Order of preference for a Godot game.** Built-in first (Jolt, Recast navmesh baking, mesh LOD import, `FastNoiseLite`), then Terrain3D if there is open terrain, then Effekseer or Material Maker only if the style bible and the effects budget call for them. Voxel Tools only for a voxel game.

## 3. Skill collection: awesome-gamedev-agent-skills

Treat the counts and pins below and in the engine sheets as historical snapshots. On 2027-01-01 the [upstream catalog](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) lists 82 skills across 12 engines, including web-game-playtest. Check the version guide before mixing a newer guide with a pinned project. For targeted modeling, effects, UI or sound studies, see [game sources by problem](game-sources.md).

`github.com/gamedev-skills/awesome-gamedev-agent-skills`. **Licence Apache-2.0.** About 12k stars. **v2.0.0 (2026-11-11): 79 skills and a router, for 12 engines** (Godot 16, Unity 9, Unreal 6, web engines 6, other engines 12, disciplines 15, genres 9, workflows 5, Ebitengine 1). Written from official docs and pinned to Godot 4.7.2, Unity 6.3 LTS, Unreal 5.8. Format: Agent Skills (`SKILL.md`), which Claude Code reads natively.

- **Size.** The skills folders total about **1.8 MB** (the repo is 4.7 MB with its banner image and docs). By group: Godot about 265 KB, Unity 225 KB, Unreal 71 KB, disciplines 327 KB, genres 153 KB, workflows 164 KB, router 59 KB.
- **Install** (the first form needs Node.js 22.20 or later):
  ```
  npx skills add gamedev-skills/awesome-gamedev-agent-skills            # add --list to preview, -a claude-code to target
  claude plugin marketplace add gamedev-skills/awesome-gamedev-agent-skills
  claude plugin install router@awesome-gamedev-agent-skills
  claude plugin install godot@awesome-gamedev-agent-skills              # or unity | unreal | web-engines | other-engines
  ```
  With many skills already installed, install the router plus one engine bundle, not everything: agents cut skill descriptions past a size budget.
- **Precedence.** Explicit requirements and accepted decisions first, then this skill's structure rules: folders, three seams, minimal code, authored environments by default, with section 6 exceptions.

The skills that matter for game building, one row each (KB is the skill's whole folder; load the matching one, not all):

| Skill | KB | What, and when |
|---|---|---|
| `router` | 59 | Detects the engine from project files and loads the 2 or 3 skills a task needs. Install it first |
| `godot-nodes-scenes` | 66 | Scene tree, instancing, autoloads, a checker for broken `res://` paths and uids (55 KB of it is the checker). Use for authored scenes (`standard.md` section 6) |
| `godot-3d-essentials` | 17 | 3D cameras, lights, `WorldEnvironment`, materials, `GridMap`, headless scene check. Use when building a 3D level scene |
| `godot-gdscript` | 13 | Typed GDScript 2.0, `@export`, `await`. Use in every code phase |
| `godot-signals-groups` | 13 | Typed signals, event buses, groups. Use for the `Events` seam and group-based level wiring |
| `godot-resources` | 11 | Custom `Resource` data, `.tres`, shared versus `duplicate_deep()`. Use for data tables |
| `godot-physics` | 14 | Bodies, areas, layers and masks, raycasts, Jolt. Use in the vertical slice |
| `godot-animation` | 15 | `AnimationPlayer`, `AnimationTree`, `Tween`. Use when characters or props move |
| `godot-ui-control` | 15 | `Control` nodes, anchors, themes, focus. Use for screens as scenes |
| `godot-shaders` | 13 | Spatial and canvas shaders with a headless compile check. Use for the approved shader families |
| `godot-audio` | 13 | Players, buses, looping. Use for the audio phase |
| `godot-multiplayer` | 16 | ENet, `@rpc`, spawner and synchronizer, two-instance headless test. Use with this skill's `net.gd` template |
| `godot-gdscript-headless-testing` | 8 | Tests with exit codes. Use for gate G3 |
| `godot-export` | 12 | Export presets, command-line export, web headers. Use at release |
| `godot-2d-movement`, `godot-tilemap` | 15, 13 | 2D controllers and `TileMapLayer`. Use for 2D games |
| `unity-scriptableobjects` | 12 | Config assets and event channels. Use for Unity data tables and the Events seam |
| `unity-navmesh` | 10 | AI Navigation baking and agents. Use for Unity AI |
| `unity-physics` | 21 | Rigidbody, layers, raycasts. Use in the vertical slice |
| `unity-build-pipeline` | 15 | Build and player settings, scripted builds. Use at release |
| `unity-build-size` | 78 | Build Report triage, texture and audio budgets. Use when a build is too big |
| `unity-csharp-scripting` | 56 | `MonoBehaviour` lifecycle, serialization, command-line compile checks. Use in every Unity code phase |
| `unreal-cpp-gameplay` | 14 | C++ reflection and the gameplay framework. Use for Unreal logic |
| `unreal-packaging` | 8 | Cook and package with `RunUAT`. Use at Unreal release |
| `level-design` | 16 | Player metrics, blockouts, gating with a soft-lock check, pacing. Use with the level-builder agent |
| `procedural-gen` | 24 | Seeded RNG, layouts, wave function collapse, noise, loot tables. **Use it to decide where authored pieces go; its code that builds meshes or terrain does not apply here** |
| `create-game-assets` | 36 | Art direction, asset pipeline, QA and licence records. Matches the lineup gate and the credits ledger |
| `game-feel` | 15 | Screen shake, hit-stop, squash and stretch. Use when polishing |
| `camera-systems` | 16 | Follow, orbit and first-person cameras, split screen. Use when the camera feels wrong |
| `input-systems` | 17 | Named actions, deadzones, rebinding. Use for controls and settings |
| `game-ui-ux` | 17 | HUD and menu rules, safe areas, gamepad focus. Use for HUD and menus |
| `audio-design` | 16 | Bus layout, ducking, adaptive music, SFX variation. Use with `godot-audio` |
| `shader-programming` | 18 | How common effects work (dissolve, outline, rim). Use for effects |
| `physics-tuning` | 18 | Fixed timestep, tunnelling, layer matrices. Use when physics misbehaves |
| `performance-optimization` | 20 | Measure first, then the biggest fix. Use in the hardening phase |
| `game-ai`, `ai-behavior-trees-utility-ai` | 22, 51 | Choosing FSM, BT, utility or GOAP, and the code for it. Use for enemies and NPCs |
| `save-systems` | 18 | Slots, atomic writes, versioned migration. Use when the game saves |
| `prototype-fast` | 6 | One-question throwaway prototype. Use before committing to a mechanic |
| `game-jam` | 10 | Scope to the clock, cut list. Use for jam games |
| `itch-publish` | 16 | `butler push`, channels, HTML5 builds. The $0 release route |
| `steam-publish` | 70 | SteamPipe and `steamcmd`. Steam has a fee: the user's call |
| `platformer`, `roguelike`, `rpg`, `fps-shooter`, `tower-defense`, `card-game`, `visual-novel`, `survival-crafting`, `puzzle` | 36, 14, 13, 14, 23, 16, 13, 12, 13 | Genre skills that compose the skills above. There is no racing or party-game skill: use `genres.md` |

Skip `game-docs` (62 KB; it overlaps this skill's `_project/` docs) unless the user asks.

## 4. Skill collection: scenario-labs/skills

`github.com/scenario-labs/skills`. **Licence MIT.** About 4.2k stars. Latest release skills-v0.63.0 (2026-11-22). Agent Skills format. The whole repo is about **62 MB** (it carries tests, evidence and ad assets), so never install it whole.

It is two different things.

**A. Scenario API-backed generation skills: PAID, off by default.** Skills such as `scenario-game-assets`, `scenario-textures`, `scenario-skyboxes`, `scenario-3d`, `scenario-sprite-animation`, `scenario-video`, `scenario-audio` and the model-family skills drive the Scenario MCP (`mcp.scenario.com`). They need a Scenario account (OAuth or an API key) and spend credits (the skills "price before spending"; pricing not verified). That breaks the $0 rule. Use only if the user accepts a logged exception, and run results through the lineup gate and `CREDITS.md` like any generated asset (`assets.md` section 3).

**B. Expert skill families that run locally and need only the application. MIT, no Scenario account, free.** A family installs as a set, because its specialists import the lead skill's scripts. Pick the family, not single skills. Sizes are each skill's whole folder.

**Blender family** (`skills/dcc/blender/`, 15 skills, about 2.7 MB). The best fit here: it is how environments and assets get modelled (`assets.md` section 4). Blender 5.x work in Python, headless or through an MCP bridge, with review loops and mesh audits.

| Skill | KB | What, and when |
|---|---|---|
| `scenario-blender-expert` | 218 | Lead: the Blender 5.x API traps, headless or live-bridge protocol, review loop and mesh-audit toolkit. Load first for any Blender task |
| `scenario-blender-export` | 62 | Export presets for Godot, Unity, Unreal, three.js; round-trip checks, LODs, collision, batch. Use before handing a model to the engine |
| `scenario-blender-uv-baking` | 192 | Seams, packing, texel density, bakes. Use for the palette-UV rule and any bake |
| `scenario-blender-texturing-shading` | 176 | PBR, procedural materials, stylized looks. Use when materials need work (follow ART_DIRECTION.md) |
| `scenario-blender-geometry-nodes` | 163 | Procedural modelling, scattering, node-group assets. Blender modelling: export the result |
| `scenario-blender-hard-surface` | 150 | Booleans, bevels, weighted normals. Use for architecture and props |
| `scenario-blender-retopology` | 246 | Clean topology and game low-poly from dense meshes. Use for generated or sculpted meshes |
| `scenario-blender-rigging` | 263 | Rigify, weights, IK/FK. Use for characters |
| `scenario-blender-animation` | 232 | Cycles, blocking to polish, NLA. Use for character animation |
| `scenario-blender-sculpting` | 186 | Heads and characters from primitives. Use for organic models |
| `scenario-blender-lighting-rendering` | 193 | Lighting setups, EEVEE and Cycles, passes. Use for lineup renders and trailers |
| `scenario-blender-hair` | 145 | Hair curves, fur, hair cards. Use for characters with hair |
| `scenario-blender-grease-pencil` | 118 | 2D and 2.5D drawing and animation. Use for 2D-in-3D art |
| `scenario-blender-previs-storyboard` | 157 | Shot lists, cameras, animatics. Use for trailers and cutscenes |
| `scenario-blender-blockout` | 238 | Metric-scale blockouts for render-to-real video. Use for video work, not for game levels |

**Godot family** (`skills/game-engines/godot/`, 14 skills, about 2.3 MB). Godot 4.7.2 skills with a Python toolkit and a GDScript kit, run headless, with GUT and gdUnit4. Needs Python 3.9+. Tested mainly on macOS; on Windows only the toolkit's locks, process checks and headless jobs were run (on a GitHub runner), not the live suites.

| Skill | KB | What, and when |
|---|---|---|
| `scenario-godot-expert` | 276 | Lead: headless `--script` jobs, `--import`, `--check-only`, command-line exports, GUT runs. Load first |
| `scenario-godot-architecture` | 153 | Folders, scenes and nodes, signals or an event bus, custom Resources, components, save and load. Use in the skeleton phase |
| `scenario-godot-3d-world` | 208 | Controllers, CSG blockout, GridMap and MeshLibrary, terrain (including Terrain3D), MultiMesh scatter, glTF import and collision. **Skip its `SurfaceTool` procedural meshes: environments are not built by script** |
| `scenario-godot-pipeline-automation` | 168 | Batch import of GLB props, naming rules, import scripts. Use when many assets arrive |
| `scenario-godot-performance-export` | 187 | Profiling, hitches, exports. Use in hardening and release |
| `scenario-godot-gameplay` | 144 | Enemy AI, state machines, behavior trees, `NavigationAgent3D`. Use for enemies |
| `scenario-godot-multiplayer` | 144 | ENet, WebSocket, RPCs, spawner and synchronizer. Use with `net.gd` |
| `scenario-godot-shaders` | 158 | `.gdshader` code and VisualShaders, toon looks. Use for the approved shader families |
| `scenario-godot-rendering-lighting` | 136 | Renderer choice, GI options, lighting. Use for the lighting pass |
| `scenario-godot-ui` | 156 | Menus, settings, HUD, containers. Use for screens as scenes |
| `scenario-godot-animation` | 180 | `AnimationPlayer`, `AnimationTree`, Mixamo retargeting. Use for characters |
| `scenario-godot-vfx` | 180 | GPU particles and game feel. Use for effects |
| `scenario-godot-audio` | 123 | Buses, mixing, many-sounds problems. Use for the audio phase |
| `scenario-godot-2d` | 150 | 2D controllers, TileMapLayer. Use for 2D games |

**Unity family** (`skills/game-engines/unity/`, 14 skills, about 5.0 MB). Unity 6.3 batch-mode and editor jobs; tested on macOS only. Batch mode needs a signed-in Unity Hub (a Personal licence must go online every 30 days): check against the $0 rule. Skills (KB): `scenario-unity-expert` 402 (lead), `-architecture` 353, `-world-building` 469 (**skip its terrain from code**), `-performance` 326, `-pipeline-automation` 338, `-rendering-lighting` 329, `-shaders` 394, `-ui` 359, `-gameplay` 330, `-animation` 351, `-vfx` 405, `-2d` 365, `-mobile` 380, `-web` 308. Use the same way as the Godot rows, for a Unity project only.

**Unreal family** (`skills/game-engines/unreal/`, 10 skills, about 2.8 MB), for an Unreal 5.8 project only. Skills (KB): `scenario-unreal-expert` 287 (lead), `-gameplay` 335, `-world-building` 291, `-performance` 284, `-pipeline-automation` 261, `-materials` 286, `-lighting-rendering` 286, `-vfx` 343, `-animation` 274, `-cinematics` 260.

**Not for this standard:** the Maya (11 skills), ZBrush (9) and Roblox (14) families, about 2 to 3 MB each. Maya and ZBrush are paid applications.

**Install** (per family; the picker's topic groups cannot be selected from the command line, so name the skills):
```
# Blender family
npx skills add scenario-labs/skills --skill scenario-blender-expert scenario-blender-animation scenario-blender-blockout scenario-blender-export scenario-blender-geometry-nodes scenario-blender-grease-pencil scenario-blender-hair scenario-blender-hard-surface scenario-blender-lighting-rendering scenario-blender-previs-storyboard scenario-blender-retopology scenario-blender-rigging scenario-blender-sculpting scenario-blender-texturing-shading scenario-blender-uv-baking
# Godot family
npx skills add scenario-labs/skills --skill scenario-godot-expert scenario-godot-2d scenario-godot-3d-world scenario-godot-animation scenario-godot-architecture scenario-godot-audio scenario-godot-gameplay scenario-godot-multiplayer scenario-godot-performance-export scenario-godot-pipeline-automation scenario-godot-rendering-lighting scenario-godot-shaders scenario-godot-ui scenario-godot-vfx
```
To stay on a reviewed state, pin the installer and the commit: `npx skills@1.7.4 add scenario-labs/skills#<commit> --skill <name>`.

**Precedence.** `scenario-godot-3d-world` teaches procedural meshes with `SurfaceTool` and `scenario-unity-world-building` teaches terrain from code. For environments, `standard.md` section 6 wins: use their blockout, GridMap, Terrain3D, ProBuilder and prefab parts, and skip building level geometry in scripts.

## 5. What to vendor first

If the user says yes to adding skills, the order that pays off most for the least size:
1. **awesome-gamedev-agent-skills**: `router` + the engine bundle (Godot about 265 KB) + `level-design`, `procedural-gen` and `create-game-assets` (about 400 KB in all).
2. **Scenario Blender family** (about 2.7 MB): it is the modelling route for environments.
3. **Scenario Godot lead + `-3d-world` + `-architecture`** (about 640 KB) if the project is Godot and the user wants the headless toolkit.
Install nothing else without a reason, and record each in `TOOLCHAIN.md`.
