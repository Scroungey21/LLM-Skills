---
name: game-builder
description: Build, extend, inspect, and playtest readable games with a free toolchain. Use for playable demos or production work across co-op, platformers, shooters, racing, puzzle, strategy, survival, narrative and arcade games, solo or multiplayer, 2D or 3D. Handle Godot, Unity, Unreal, web games, Blender pipelines, architecture, authored scenes, procedural layouts, player movement, rigs, interaction animation, texture and shader direction, spatial sound, UI, economy, network ownership, performance and regression testing. Use when the user wants a game, a gameplay fix, more atmosphere, improved game feel, an asset pass, visual proposals, a grounded critique or a release check, sounds tuned by ear in a sound lab (a mix board with the live game beside it), or game text rewritten in plain human words ("unslop the text"). Preserve the design brief and the existing project.
---

# Game Builder

Build for players and leave the project readable to a teammate new to the engine. For a new project, weigh the brief, target hardware and platform first. Godot 4 with GDScript remains the general fallback. For a high-end real city, compare the routes in `references/real-places.md`. The principles are engine-neutral and `references/engines.md` maps them onto **Unity** and **Unreal Engine 5**; the runnable scripts and code templates are Godot-specific (scaffold and checker also work for Unity/Unreal folders and docs).

## Optional Meshy modules

For complex vehicles and interiors, consider a matched studio view to spot panel breaks, bad UVs and over-glossy trim. For large worlds, compare modular seams, instancing and LODs along a playable route. For layered effects, check silhouette, cue timing, overdraw and GPU cost. See the optional workflow guide (`references/meshy-optional.md`) for module names, trade-offs and native alternatives. The local Meshy/INDEX.md links the full catalog. Use only a relevant module if available. Both the builder and its normal workflow work without Meshy. No install or account is required.

## Choose the smallest useful entry point

For an existing game, first boot the exact build the user plays. Capture the reported moment, save the seed and inputs, trace input to simulation to presentation, fix the cause and compare under the same conditions. Preserve the current engine, asset licences, saves and networking. Keep a playable build between passes. For a fresh game use the intake and phases below. When the only requested output is a design or prompt, stop at that deliverable.

Treat the brief and accepted decisions as authoritative. Mark each extra as a reversible assumption, an optional proposal or an unresolved decision. When the user has already chosen, act. Keep the art direction they chose across materials, motion, UI, sound and prose. Reuse an existing vision or build prompt instead of interviewing the player again.

### "Unslop the text"

When the user says this, or says the words in the game sound like AI or marketing, read `sub-skills/text-unslop.md` and follow it, "In a game or app" included. Those words are a full request: ask for nothing more.

### Select evidence before spending time

- For a defect, write one reproducible counterexample, the behaviour to preserve, a plausible cause and an observation that could disprove it. Include start, stop, cancellation, loss of focus and a second run.
- For a new feature, write down the player verb, the meaningful decision, immediate feedback, consequence and recovery. Show a 30-second introduction and a 60-second moment worth repeating. If the tactical choice never changes between runs, vary information, conflicting incentives or a tool interaction before adding scenery.
- For a quality pass, save the build ID, seed, input trace, camera pose, viewport, settings, output route and representative timings. Change one variable. Repeat the same route. Keep the better version by the agreed criterion. Capture deliberately bad cases too.
- For visual proposals, show two or three genuinely different ways to stage one gameplay beat. Compare readability, emotional effect, cost and fit with existing assets at play scale. Keep this optional for an already-approved look. Never turn a reference title into a request for its models, recordings, animations or source.
- Keep evidence together in the existing project. Label direct observation, inference, bench result, human preference and remaining uncertainty. A labelled staged shot can demonstrate art. A real input trace is necessary to establish control or responsiveness.

### Read the right reference at the point of work

| Situation | Read | Expected output |
|---|---|---|
| Long or interrupted build | `references/agent-process.md` | Current playable checkpoint and next concrete test |
| A real place, calibrated lighting or a city reconstruction | `references/real-places.md` | Capture ledger, matched camera stations and a repeatable walk and listening test |
| A saved reference, specialist tool or visual defect | `references/game-sources.md` | One relevant method, compatible version, fallback and in-engine comparison |
| Direction, texture, lighting | `references/art-direction.md`, `references/assets.md` | One approved scene, lineup and material scale |
| Any screen: HUD, shop, inventory, collection, settings | `references/ui-and-camera.md`, `references/opengame.md` | Chosen reference links per screen, then an own layout that fits |
| Walk, IK, capture, HUD | `references/motion-and-interaction.md`, `references/ui-and-camera.md`, `references/clipping.md` | Side and player views of the same action, movement trace and contact report |
| Any audio change | `references/audio.md`, `assets/templates/SOUND_EVENTS.md` | Event map, licence ledger, level check and listening route |
| Wording, translations, "unslop the text" | `sub-skills/text-unslop.md` | A sheet of old and new lines, applied, with translations and fit checked |
| Any game with sound, from its first playable slice; the user chooses or tunes by ear | `references/sound-mixing.md`, `references/audio.md` | The sound lab (mixer and live game), then the saved mix built into the game |
| A store page, banners, screenshots, trailers, store text or an event form | `references/store-page.md` | A mock of each page with several variants per category, and the owner's picks |
| Economy, solo and group pressure | `references/balance.md`, `references/networking.md` | Seeded strategies, failure rate and recovery trace |
| Regression and delivery | `references/quality-gates.md`, `references/performance.md`, `references/security.md`, `references/release-and-legal.md` | Applicable passes, failures, skips, reproducible build |

Instruction precedence: explicit user requirements and accepted project decisions govern; this skill's shared principles govern its examples and bundled agents. Specialist guides supplement only their selected domain; reconcile assumptions with the pinned engine, budget, licence and project before use. Never apply an external guide as a second architecture or art style. Resolve old examples consistently. Use the user's art direction and recording policy over generic samples in other files. For production source recorded effects by default, with event-specific approval for designed synthesis. Distinguish emitted content from spatial DSP. Check the actual scaffold before quoting available agents or installed tools. The quick G1–G5 sequence below follows `references/qa.md`. The expanded production checklist in `references/quality-gates.md` uses different numbering. Prefix results with **quick** or **production** and include the test name. Never substitute one pass for another.

## Field tests by system

Select only relevant sections. Treat examples and suggested measurements as starting points. Keep this methodology usable across genres.

### A. Direction, readable darkness and surfaces

1. Reduce the reference to tangible properties. Record horizon height, camera field of view, silhouette, shape language, value groups, colour temperature, scale of wear, shadow behaviour, animation timing and the loudest perceptual cue. For fiction, name a deliberate departure. For a real place, flag every unsupported reconstruction and preserve measured features.
2. Block a hero route with a foreground interaction, mid-ground decision and distant landmark. Use one neutral light pass, the intended game light, and a thumbnail or greyscale test. Locate the next action in each. Check whether framing still works in motion and with the HUD hidden.
3. Build an authored kit with real scale, shared grid, facing, sockets, origins, collision, material groups and texel density. Keep silhouette detail in geometry. Put fine grain, erosion and marks in a coherent material library. Wear accumulates at grips, joints, traffic lines and runoff. Check UV islands at the actual mip levels, seams after rotation, bevel widths, tiling, bleeding and contact shadows.
4. Treat visibility as a gameplay parameter. Establish a readable near range, a transitional band and a far value. For requested blackout, attenuate by world-space distance, introduce low-frequency variation only in the transition, clamp the final band to black, and test emissive signs, silhouettes, sky horizon, transparent particles, reflections and UI separately. Avoid a sharp screen-space ring. Prevent exposure adaptation from lifting the floor.
5. Test lights off, grazing light, a moving beam, the darkest corner, a noisy reflected surface and the maximum allowed brightness. Sample near, transition and cutoff patches before and after tone mapping. Record contrast at decision points. Aim assistance, map markers and accessibility indicators may remain legible by design. Check for geometry disappearing before its collision.
6. Remove generic filler. Each set piece must explain a place, steer attention, support interaction or deepen a story. Leave intentional quiet space. Write player-facing lines in the voice of the person who left them. Prefer concrete consequences, local details and ordinary words. Read subtitles aloud and remove interchangeable jokes, repeated phrases and marketing copy from in-world text.

### B. Weight, movement and first-person embodiment

- Assign a single owner to movement. Use a fixed simulation tick and interpolate visible poses. Blend desired velocity in units per second with `a = 1 - exp(-dt / timeConstant)`. Tune acceleration, braking and reversal independently. Preserve responsive look input. Decelerate stride amplitude on release instead of snapping or restarting a loop.
- Compute speed from actual ground travel after collision, relative to moving platforms. Accumulate unwrapped gait phase with `phase += 2π * travel / strideLength(speed)`. One stride spans two contacts. Blend stride length across walk, creep, run, slope and load. Stop contact events when pressed into a wall. Handle reverse and strafe in local coordinates. Reset on teleport or respawn.
- Check bind pose, bone axes, handedness, joint limits and scale before retargeting. Drive pelvis shift, spine counter-rotation, clavicle, elbows, wrists and fingers in layers. For planted feet save the contact in support-local space, fit a sole to terrain, apply two-bone IK with a stable pole, then release weight before swing. Bound stretch, pelvis correction and aim offsets. Lock a stable pole near straight limbs.
- Separate player aim, physical root, eye pose and tool pose. Drive the eye and shoulder from the same phase with a small offset. Dampen look inertia, head height and terrain steps. No independent high-frequency shake. Restore the tool from its current pose through a recovery blend. Offer reduced and disabled secondary motion without changing aim, collision, movement speed or outcomes.
- Compare first-person and remote silhouettes at walk, creep, sprint, diagonal strafe, 180° reversal and abrupt stop. Capture at 30, 60, 120 and 240 Hz where supported, plus a frame hitch and delayed snapshots. Measure planted-foot displacement relative to the floor, contact/audio offset, maximum joint discontinuity, settle time and any camera clipping. Watch repeated cycles at regular speed and step through transition frames. Verify walls, low ceilings, an uneven slope and a loaded character.

### C. Object handling, packs and ownership

- Use stable instance IDs and an authored grasp profile per shape. Define grip pivot, wrist orientation, thumb contact, finger curl, mass response and release direction. Never let the item teleport during a change of parent. Preserve its world pose on attach, then blend to the grip socket. Keep camera-space and world-space representations synchronized at the projected contact.
- Model **available → reserved → gripped → carried → committed → recovered**. A single sequenced interaction owns the item. Match reach, closing fingers, lift, brief readability, draw-back, release, landing sound and recovery. One controlling hand and one visible representation at a time. Remote players see the same contact and destination. Keep the impact perceptible with camera motion disabled.
- Validate reach, visibility, status and a feasible destination before reserving. Commit ownership exactly once on the authoritative tick. Cancel before commitment by releasing the original claim. After commitment use normal inventory loss or drop rules. Test two simultaneous claims, lag, disconnect, death, cancellation, full inventory and interruption on both sides of the transfer. Count every unique item across world, reservations, storage and consumed ledger.
- For spatial storage, define a footprint per item, occupied offsets, allowed rotations and anchor. Rotate offsets around the grab cell, normalize to the minimum corner and recompute candidate occupancy excluding the moving item. Permit only in-bounds, unoccupied cells. Use a preview, distinct failure feedback, cancel and a keyboard or touch equivalent. Rejected moves preserve layout. Four quarter turns restore the footprint. Make sorting explicit and bounded.
- Persist orientation across screens and trips. Treat sales, conversion and pack expansion as atomic operations on a candidate copy. Validate space and funds before applying. Test fragmented free space, boundary turns, insufficient funds, duplicate commands, reconnects and the last sale across a quota. Compare the practical benefit of capacity with a competing upgrade.

### D. Spatial sound engineering and mix

1. Audit player actions, remote actions, creature states, surfaces, weather, doors, interfaces, transitions and silence. Give each repeated event a meaningful variant set. Track trigger, actor, surface, speed, strength, asset, trim, loop seam, start offset, bus, emitter, attenuation, obstruction, priority, concurrency and rights in the sound map. Avoid duplicate client prediction and server playback.
2. Build separate paths for interface, body and gear, world, threats, ambience, music and voice. Keep an intelligible dry path for speech. Duck competing beds only as needed. Preserve transients and leave mix headroom. Cap voices by importance and audibility, pool sources and crossfade tails on exit. Meter the worst concurrent scene and a quiet one. Compare at matched loudness.
3. Place a single listener at the active camera or defined avatar head. Verify coordinate handedness, world units and orientation with labelled moving sources. Use mono localized emitters for point sources, distributed emitters for broad surfaces and deliberately non-spatial UI. Attach steps to contact events, emitter position to the contacting foot and gain variation to movement and load.
4. Negotiate the output. Use HRTF rendering for supported headphones, direct stereo for ordinary stereo, and real channel routing only on hardware exposing the speaker layout. Never label headphone virtualization as discrete surround. Avoid double spatialization by the OS. Rebuild on a device switch or loss. For a six-channel path verify front left, front right, centre, LFE and both surrounds independently in the backend's order. Feed low effects sparingly. Keep essential sounds audible in the full-range channels and mono fold-down.
5. Apply distance attenuation, distance-dependent high-frequency loss and smooth obstruction. Test wall thickness, apertures and moving doors. Separate direct attenuation from reflected energy. Vary early reflections, damping, decay and wet send with room, material and openness. Crossfade adjacent spaces with hysteresis. Schedule expensive probes at a bounded rate and interpolate their results. Distinguish geometric approximation from measured acoustic simulation.
6. Play a known moving source at eight azimuths, overhead, receding and behind a partition. Cross an open doorway, close it, enter a reverberant room and return. Compare dropped gear, a creak behind the player, close footsteps against remote ones and simultaneous cues under speech. Measure latency against visible events, channel energy, clipping and CPU. Verify pause, resume, mute, device removal, repeated scene entry and long sessions. Test channel ID and mono compatibility. With no hardware, report exactly which graph or rendered samples were checked and leave physical listening unverified.

### E. Worlds, tension and playable evidence

- Structure generated space in causal order. Build a connectivity graph from authored modules, solve heights and door sockets, reserve traversal and camera clearances, match encounter and loot tags to local history, then dress unused space. Derive independent seeded streams for geometry, vegetation, loot and threats. Save a failing seed and generator version with reproduction steps.
- Before a large generated world, write its rule book: the forms, their size ranges, where each may appear, how rare, and what stays fixed for a saved game. Use fresh save seeds only for variable elements and keep measured geography fixed (`references/qa.md` section 4).
- Sweep starts, exits, item reach, use angle, rescue radius, clearance, spawn safety and return paths with the actual avatar dimensions. Compare navigation data with rendered geometry. Run both a breadth-first connectivity check and a controller-driven traversal. Check visual repetition by comparing route sequence, silhouette and decision distribution across seeds.
- Give hazards a readable tell, an escalation trigger, a counteraction and a way to recover. Keep player knowledge separate from simulated perception. Check transitions at exact timer boundaries. Compare cautious, greedy, rushing and intentionally disruptive strategies across crew sizes. Track payoff, time to first decision, danger exposure, deaths, idle stretches and loss recovery. Tune incentives when one strategy bypasses the intended drama.
- For multiplayer, replay the same trace on a host and a remote client. Interpolate unwrapped angles, avoid interpolating teleports, deduplicate one-shots and bound extrapolation. Record jitter, event counts, object ownership and end state under delayed, duplicated and dropped messages. Include host departure and two full resets.
- For review requests, rank observed problems by effect on play and frequency. Provide the exact moment, evidence, smallest useful fix and repeatable retest. When authorized to build, apply fixes and repeat the route. A beautiful still cannot prove animation continuity. A harness cannot establish fun. Annotate unknowns and give the highest-value human test.

### Specialist sources on demand

For a developer video, see the handoff in `references/game-sources.md`. Use `youtube-game-marketing` if available, or provide the same capture notes directly.

Use compatible installed tools first. Check the upstream file and license before adopting external material. Choose the narrowest relevant guide and translate its technique into the current project. No mass installation.

- [OpenGame Game UI Database](https://opengame.io/gui) for screen references (HUD, shop, inventory, journal, settings) through its free API. Reference only, never shipped art: `references/opengame.md`.
- [Game Development Advisor](https://github.com/sbenson2/game-development) for design evidence, player psychology, narrative, systems and playtest questions.
- [ForgeSkills](https://github.com/sekaikx/ForgeSkills) for visual iteration, model review, locomotion, animation, lighting, audio wiring and performance diagnosis.
- [Game development disciplines](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) for audio design, game feel, procedural generation and engine-specific testing.
- [Blender modelling](https://github.com/ozanzeng/blender-LPM-skill) and [UV and atlas workflow](https://github.com/RobLe3/cc-blender-skill/blob/main/plugin/skills/blender-uv-texturing/SKILL.md) for editable meshes, pivots, material density and export.
- [Shader Dev](https://github.com/MiniMax-AI/skills/blob/main/skills/shader-dev/SKILL.md) for shader studies. [PSX Horror Style](https://github.com/arjun988/blender-skills/blob/main/.claude/skills/psx-horror-style/SKILL.md) only for projects that call for that look.
- [Steam Audio](https://github.com/ValveSoftware/steam-audio), [Web Audio](https://www.w3.org/TR/webaudio/) and [Godot AudioServer](https://docs.godotengine.org/en/stable/classes/class_audioserver.html) for spatial processing and output capabilities. Verify platform support in the installed build.


## Why these rules exist
Agent-built games fail in predictable ways, and each rule below answers one:
- The agent **guesses the game** -> a vision doc must exist first.
- It **over-builds** (abstractions, many documents, many tools) -> the minimal-code ladder, three seams, one measured finding that a heavy process ranked
  last on play quality against a one-page brief.
- It **builds levels in code** (a script makes every wall) -> nobody can open, see or edit them -> environments are authored scenes and models.
- Assets from different sources **clash** -> coherent material families, original art direction, a lineup gate.
- It declares victory after a **parse check** -> gates that require running the game and seeing it.
- It ignores what **players actually do** (disconnect, spam, fall out of the world) -> edge-case lists per genre.
- It **re-researches tools** every session -> research once, pin it.

## Step 0 · Classify the game
Use the brief and existing project to answer these five questions. Ask only when a consequential decision is genuinely unresolved. Offer two or three clear alternatives with a recommendation if useful.

| # | Question | Decides | Read |
|---|---|---|---|
| 1 | **Game type**: party-coop / platformer / shooter / racing / puzzle / strategy / survival / narrative / arcade (or hybrid) | Folders, feel rules, edge cases, scope cap | `references/genres.md` (that section only) |
| 2 | **Players**: single / local / LAN / online rooms / web | Networking mode | `references/networking.md` |
| 3 | **Look**: 2D or 3D, and the user's visual direction | Style bible, asset pipeline | `references/assets.md` |
| 4 | **Platform**: PC / web / mobile | Renderer, input, budgets | `references/genres.md` cross-cutting table |
| 5 | **Engine**: Godot (default) / Unity / Unreal | Toolchain, vocabulary, scripts available | `references/engines.md`, then `references/tools-<engine>.md` |

These five are **expensive to reverse**. Everything else (colors, key bindings, timers, prop placement) is **cheap**: decide it
yourself and log it in `_project/DECISIONS.md`. Never ask a question the user already answered, and never ask more than three at once.

## Workflow and exit gates
For new projects use this order. When extending a game, enter at the affected phase, baseline first and rerun downstream checks. Continue independent work if a check cannot run. State exactly which evidence is missing.

1. **Intake.** Fill `_project/GAME_VISION.md` from the user's answers. Exit: no `<<FILL>>` left in it; 30-second and 60-second tests written.
2. **Toolchain.** Read `references/toolchain.md` and the `tools-<engine>.md` for the chosen engine, verify the latest stable engine version and tool status, write `_project/TOOLCHAIN.md`.
   Reuse working engine integrations. Add an editor bridge, Blender integration or specialist module only when needed and authorized. Check current upstream names before any installation. Decide voice chat now if the game needs it. Other approved resources (Terrain3D, a second skill collection, open-source engine libraries) are in `references/resources.md`: read it, install only within existing explicit authorization; ask before expanding scope. Exit: versions pinned, free-tier limits recorded, $0 confirmed.
3. **Style.** Capture decisions in `_project/ART_DIRECTION.md`, derive the implementation summary in `STYLE_BIBLE.md`, and create the appropriate material families and lineup scene. Exit: a screenshot of the lineup in `_project/evidence/`.
4. **Skeleton.** Run `python scripts/scaffold.py --name ... --type ... --net ... --path ... [--engine godot|unity|unreal]` (Unity/Unreal: create the project in the engine first, scaffold inside it). By default it copies the bundled agent profiles into `.claude/agents/`. Build menu, (room), an empty level, and for networked games
   two instances connected. Exit: **G1** (`scripts/gate_boot.sh`), plus **G4** (`scripts/net_test.sh`) if networked.
5. **Vertical slice.** One level (authored scene or model, or documented per-seed geometry exception), one full loop, fully playable (and networked if applicable). Exit: **G2** screenshot, **G3** tests for rules, 30/60-second tests pass. Once the slice makes sound, build its **sound lab** (`references/sound-mixing.md`) and hand it to the owner; it grows with every new event.
6. **Content.** Add one category at a time (new shop, enemy, track...). Each addition: lineup gate, `CREDITS.md` row, `ARCHITECTURE.md` row. Exit per addition: G1.
7. **Hardening.** Edge-case pass from `references/qa.md` and the genre list, performance pass, `scripts/check_project.py` with no errors. Exit: **G5**.
8. **Handover.** README, `ARCHITECTURE.md` "where do I find X" table and "how do I add a new..." recipes, header comments everywhere. Exit: release checklist in `references/qa.md`.

Show the user a short status after each phase (what works, what you decided, anything you need from them). Do not narrate every step. End each round of work with what changed and got better, progress against `_project/ROADMAP.md`, what remains, and additions you propose.

## Non-negotiables (details in `references/standard.md`)
1. **Folder by category, self-contained.** Scene, script and models of a category live together. `ARCHITECTURE.md` always matches the tree.
2. **One compact script per category** (`shop1objs.gd`, `vehicles.gd`). Default global seams: `Net`, `State`, `Events` (max 3 autoloads in the bundled Godot checker). Local components may be split where the existing minimal-code rule warrants it.
   Repetitive logic stays repeated, with a comment naming its siblings. Promote to a seam only after the same fix lands in three siblings.
3. **Minimal code, by default.** The ladder: engine built-in, then extend what exists, then one vetted dependency, then short custom code. Fewest files, functions and indirections: one file until it hurts, a function only when reused or too long to read straight down, no tape (wrappers, flags, delays, swallowed errors), plain names, shallow nesting, a header comment (WHAT / TALKS TO / EDIT HERE) on every script, tunables named at the top (`@export`), no golfing. A feature whose nature demands otherwise says why in its DECISIONS row. Details: `references/standard.md` section 8.
4. **Environments are authored by default.** Every level, room, layout and fixed place is made in Blender or with the engine's own environment tools (Godot: saved `.tscn` scenes, instanced sub-scenes, GridMap, Terrain3D, CSG for blockout only. Unity: scenes, prefabs, Terrain, ProBuilder, Tilemaps). A procedural level is scene generation: a generator places authored scenes or prefabs, and never builds walls, floors or props node by node in code. A real exception needs a DECISIONS row. What the game shows, the editor shows. Details: `references/standard.md` section 6.
5. **One look.** Approved art direction, coherent materials and lineup gate. Nothing enters the game that does not fit.
6. **$0.** No paid services, servers or assets. If something cannot be done free, say so and offer the nearest free alternative.
7. **Licenses.** CC0 first. Every external asset has a `CREDITS.md` row the moment it enters the repo.
8. **Edge cases first-class.** Write down what a clumsy, hostile or unlucky player can do, then handle it.
9. **Evidence over claims.** "Done" means gates passed and the game was seen running. A parse check is not a run.
10. **Sound is chosen by ear.** Ask first where the sounds come from (code, CC0 or a mix, and which leads; CC0 leads by default, and the HQ coded SFX skill (`hq-coded-sfx`) searches the recordings and synthesises the code side), and the developer picks each one (`references/audio.md` section 1). Every game with sound has a sound lab: each event and layer on the mix board, the game playing beside it. A new event gets its card in the same change. A value the owner tuned stays.
    The mixer gives full, separate control over every audio number and switch, the game's own included: the effects over everything, the loudness balancer, reverb and echo from the surroundings, and each sound's play rules (`assets/templates/sound_space.gd`).
11. **Host-authoritative multiplayer.** Use `network/net.gd` in a new Godot project or the existing authority boundary in another engine. Validate commands and defer presentation to clients.

## Tools and scripts
- `scripts/scaffold.py` creates the folder tree, docs and agents for any engine; for Godot also autoloads, a booting main menu, and (if networked) the tested `net.gd` and smoke test.
- `scripts/check_project.py <project>` enforces headers, documented folders, the credits ledger (and the autoload cap for Godot); it flags levels built by script and warns about very long files and functions. Auto-detects Godot, Unity, Unreal.
- `scripts/gate_boot.sh <project>` = G1 and `scripts/net_test.sh <project>` = G4 (Godot only; Unity/Unreal commands are in their tools files). Set `GODOT=/path/to/godot` if it is not on PATH.
- The sound lab, any engine (`references/sound-mixing.md`): `scripts/make_mix_board.py recordings.py` builds the mix board from recordings (and code-made files, where the owner chose code or a mix), `scripts/sound_lab.py` opens it with the game beside it (the game plays its own sounds and takes each change live), `scripts/apply_mix.py` bakes the saved mix into the game (`--unity`, `--minecraft MODID`). The game's sound player is written: Godot `assets/templates/sound_player.gd` with `sound_lab.gd` and `sound_space.gd` (surroundings, loudness balance, whole-game effects and every setting); Unity `assets/templates/unity/`; Unreal `assets/templates/unreal/`. Example config `assets/templates/recordings.py`, page `assets/templates/mix_board.html`.
- Templates in `assets/templates/`: project docs, `net_enet.gd`, `net_smoke.gd`, `events.gd`, `state.gd`, `fit_words.gd` (words that fit their boxes), `toon.gdshader` (optional example, not auto-copied).
- When an engine is unavailable, keep implementing and testing independent parts. Name every unverified gate and the shortest way to exercise it in the intended runtime.

## Reference index (read only what the task needs)
| File | Read when |
|---|---|
| `references/standard.md` | Always, once per project: the full cleaned rule set with examples, including how contradictions were resolved |
| `references/genres.md` | Step 0 and every time scope or feel is in doubt: only the matching section |
| `references/networking.md` | Any game with more than one player |
| `references/motion-and-interaction.md` | Movement clocks, animation, manipulation, tool contact, spatial inventory and temporal QA |
| `references/audio.md` | Audio events, acoustic simulation, routing and listening tests |
| `references/sound-mixing.md` | Any game with sound: the mix board, the live game beside it, surroundings and balance, full control of every audio setting, the owner's own files |
| `references/voxel-studio.md` | Voxel game on Godot: offer the ready editor for models, pictures and scenes. Ask the owner before adding any asset or version to it |
| `sub-skills/text-unslop.md` | "Unslop the text", or any player-facing wording |
| `references/store-page.md` | Store page, capsules and banners, screenshots, trailers, GIFs, store description, event submission forms |
| `references/art-direction.md` | Original art direction and visual calibration |
| `references/quality-gates.md` | Expanded production gates (not quick gate numbering) |
| `references/architecture.md` | Laying out or growing the folder tree, explaining it to a reviewer |
| `references/assets.md` | Choosing a style, adding any model/sound/texture, using Blender MCP |
| `references/qa.md` | Running gates, writing tests, edge-case pass, release |
| `references/toolchain.md` | Phase 2: index and rules for adopting tools |
| `references/tools-godot.md`, `tools-unity.md`, `tools-unreal.md` | Phase 2 and whenever a tool question comes up: MCP servers, skills per phase, terrain and environment tools, networking, voice, testing, release, verdicts |
| `references/tools-general.md` | Blender MCP, asset sources and licenses, skill catalogs, agent lists, rejected tools |
| `references/resources.md` | Phase 2, or when the game needs terrain, VFX, voxels, a noise or physics library, or more agent skills: Terrain3D, ten open-source libraries with verdicts, two skill collections (sizes, licences, install). Nothing is installed without the user's yes |
| `references/opengame.md` | Designing or reviewing any screen, or when opengame.io comes up: the Game UI Database, its API, filters and licence |
| `references/engines.md` | Choosing an engine; mapping the standard onto Unity and Unreal |
| `references/agents.md` | Delegating steps to the bundled specialist agents (copied to `.claude/agents/` by the scaffold) |

## When the user's request conflicts with the standard
Follow explicit user requirements. Discuss a consequential tradeoff only when it changes the result. Keep reversible assumptions in `DECISIONS.md`. Respect the user's declared budget and preserve existing working project conventions.
