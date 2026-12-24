# The Standard (your original brief, cleaned up)

> Written with Godot vocabulary. For Unity or Unreal read `engines.md` beside it: it maps every term, folder layout, seam and gate.

This is the rule set every game follows. It is your original instructions with contradictions
resolved, vague phrases made checkable, and an example under each rule.

## Contents
1. What changed and why
2. Vision and fun
3. Visual style
4. Assets and sourcing
5. Tool research
6. Architecture (folders) and environments
7. Code organization (files)
8. Code style (minimal code, by default)
9. Networking and backend
10. Budget
11. Edge cases
12. Quality gates ("bug-free")
13. Decisions and questions
14. Definition of done
15. Human handover

---

## 1. What changed and why

| Original wording | Problem | Standard rule |
|---|---|---|
| "Separate everything into folders" + "don't make it too modular" | These pull opposite ways | **Folders by category, one compact script per category, abstraction only at three named seams** (§7) |
| ".cs files", "prefabs" | Unity words in a Godot project | GDScript `.gd` files; a prefab is a scene `.tscn` |
| "Ask me, or come up with an answer" | No rule for which | **Ask only about expensive-to-reverse choices; decide the rest and log it** (§13) |
| "Bug-free" | Can't be instructed, only verified | **Five gates** that must pass before "done" (§12) |
| "Fewest instructions that do the most work" | Not measurable | The minimal-code ladder, file rule and function rule (§8); no hard size caps |
| "Make the levels" / "random levels" | A script builds every wall: nobody can open, see or edit the level | Environments are authored scenes and models; procedural means placing authored pieces (§6) |
| "No visual deviation" | No test for it | **Lineup scene gate** (§3) |
| "Free assets as much as possible" | No license rule | **CC0 first, ledger for everything else** (§4) |
| "Research tools online" | Agents wander the web every session | **Research once, pin in `TOOLCHAIN.md`** (§5) |
| "Peer to peer" | Means different things | Defined per case in `networking.md` |
| "Make the game fun" | Not actionable | **30-second / 60-second rules** (§2) |

---

## 2. Vision and fun

**Rule.** Before any code, `_project/GAME_VISION.md` exists and is filled in. The agent never guesses the
game. If a field is missing, it is either asked (if expensive) or decided and logged (if cheap).

**Rule.** Two playability tests every game must pass:
- **30-second rule:** a new player can state the goal after 30 seconds without reading text.
- **60-second rule:** the first moment of fun (a hit, a catch, a win, a laugh) happens within 60 seconds.

**Rule.** Rounds, not marathons, unless the genre demands otherwise. Target session length is written in the vision doc.

**Example: `GAME_VISION.md` (filled in)**
```
Pitch:        Four friends rob a haunted mall before the guard ghost wakes up.
Type:         party-coop
Players:      2-4, online rooms (host-authoritative)
Camera:       third person, fixed distance
Controls:     WASD move, Space jump, E grab, hold LMB throw
Goal:         Carry 5 loot items to the van before the timer ends.
Fail:         Timer hits zero, or all players are caught.
Session:      8-12 minutes, 3 rounds
Fun source:   Physics chaos while carrying awkward loot together.
Style:        low-poly-flat (see STYLE_BIBLE.md)
Platform:     Windows/Linux PC builds, 60 FPS on integrated graphics
Out of scope: voice chat, progression, skins
```

---

## 3. Visual style

**Rule.** One coherent original direction in `ART_DIRECTION.md`, implemented in `STYLE_BIBLE.md` with appropriate material families. Nothing is added that does not fit.

**Style options** (examples; no default or required choice):

| Style | Best for | Agent-friendliness | Risk |
|---|---|---|---|
| **Low-poly, flat or toon shaded** | Almost everything 3D | High: primitives in Blender, free CC0 packs match | Needs coherent lighting and materials |
| Simple-geometry blobs (Fall Guys / Among Us 3D) | Party games, few characters | High: capsules and spheres, minimal rigging | Looks bland without good colors and sound |
| Goofy old-school 3D (Goat Simulator, Who's Your Daddy) | Comedy physics games | Low: charm depends on janky physics and uneven assets | Hard to keep bug-free and consistent |
| 2D pixel art | Platformers, puzzle, RPG | Medium: needs consistent pixel scale | Mixed pixel densities break the look |
| 2D flat vector | Puzzle, casual, UI-heavy | High | Style drift between assets |

**The lineup gate.** Every new asset is placed in `_project/lineup.tscn` next to existing assets, under the
approved lighting and materials. If it looks like it came from a different game, it is rejected or re-skinned.

**Example only: `STYLE_BIBLE.md` for a chosen flat-toon look**
```
Style:        low-poly-flat
Palette:      shared/palette.png (16 colors, see swatches below)
Shader:       shared/toon.gdshader (2 light bands, thin rim light, NO outlines)
Poly budget:  character <= 800 tris, prop <= 300 tris, building <= 2000 tris
Proportions:  chunky; head = 1/3 of character height
Lighting:     one sun, soft ambient, no baked shadows
Forbidden:    realistic textures, normal maps, photoreal HDRIs, gradients on models
```

---

## 4. Assets and sourcing

**Rule: sourcing order.** Stop at the first option that works.
1. Engine primitives (CSG boxes, capsules, spheres) for blockouts only, saved as scene nodes and replaced by a Blender model or an authored scene before the level counts as done (§6). A simple prop is a saved scene of primitives, never a script that builds them.
2. **CC0 packs** in the target style: Kenney, Quaternius, KayKit (all CC0), Poly Haven for textures and HDRIs (CC0).
3. Poly Pizza / Sketchfab filtered to CC0.
4. **Blender MCP** for anything custom, modelled and textured to match the approved direction.
5. Generative AI services last, only if they pass the style gate and the $0 rule (see `toolchain.md`).

**Rule: license ledger.** Every external asset gets a row in `_project/CREDITS.md` the moment it enters the repo.
CC0 needs no credit but is still logged. CC-BY is allowed only if its credit line is written. Anything else is rejected.
Some packs forbid reselling or redistributing the raw pack (Quaternius, for one): ship assets inside a game, never as a standalone bundle.

**Rule: Blender to Godot pipeline.** Export `.glb`.
- 1 Blender unit = 1 meter, forward axis as Godot expects, transforms applied.
- Origin at the base center of the object.
- Collision shapes are separate simple meshes named with Godot import suffixes (`-col`, `-colonly`, `-convcolonly`), never the visual mesh.
- Shared material families where appropriate; named per-asset slots, textures and specialised shaders when needed.

**Example: `CREDITS.md`**
```
| Asset                 | Source        | License | Author      | Used in               |
|-----------------------|---------------|---------|-------------|-----------------------|
| Dungeon wall pack     | kenney.nl     | CC0     | Kenney      | levels/mall1/         |
| Adventurer character  | kaykit        | CC0     | Kay Lousberg| characters/players/   |
| shelf_long.glb        | made in Blender (MCP) | own | agent  | levels/mall1/shops/shop1/ |
```

---

## 5. Tool research

**Rule.** Research happens **once**, at project start (start from `toolchain.md`, which indexes the per-engine tool lists), and the result is pinned in `_project/TOOLCHAIN.md`:
versions, install commands, license, and a one-line "why". Agents read `TOOLCHAIN.md`; they do not re-research.

**Vetting test** (a tool must pass all):
1. Maintained recently and widely used.
2. Free for our use and license-compatible.
3. Works with the pinned engine version.
4. Removes more work than it adds (the simplicity rule applies to tools too).

Heavy "AI studio" frameworks fail test 4 for this project type: one published measurement found a 30-document
process ranked last on play quality against a one-page brief. Mine them for ideas; do not adopt them wholesale.

Approved resources for later use (Terrain3D, two free skill collections, ten open-source engine libraries) are listed with licences and verdicts in `resources.md`. Nothing from it is downloaded or installed without the user's yes.

**Example: `TOOLCHAIN.md`**
```
Engine:       Godot 4.7.1 stable (pinned; do not upgrade mid-project)
Language:     GDScript
Godot MCP:    claude mcp add godot -- npx @coding-solo/godot-mcp   (MIT)
Blender MCP:  claude mcp add blender uvx blender-mcp   (MIT; set DISABLE_TELEMETRY=true)
Tests:        GUT 9.x (matches Godot 4.x), run headless
Assets:       Kenney, Quaternius, KayKit (CC0)
Rejected:     Hyper3D generation (style drift, needs API key), Tailscale GDExtension (Linux-only, early)
```

---

## 6. Architecture (folders)

**Rule.** The folder tree is the table of contents of the game. A person who has never opened Godot must be
able to find anything by guessing the category. Each category folder is **self-contained**: its scene,
script, and models sit together, so one folder answers one question.

**Example: default layout**
```
res://
  _project/            GAME_VISION, STYLE_BIBLE, DECISIONS, CREDITS, TOOLCHAIN, ARCHITECTURE, lineup.tscn
  levels/
    mall1/
      mall1.tscn  mall1.gd            the level itself and how its shops connect
      shops/
        shop1/  shop1.tscn  shop1objs.gd  models/
        shop2/  shop2.tscn  shop2objs.gd  models/
  characters/
    players/    player.tscn  player.gd  models/
    enemies/    guard.tscn   guard.gd   models/
  vehicles/     van.tscn  vehicles.gd  models/
  objects/      props shared by several levels
  ui/
    main_menu/  room/  hud/  game_over/  victory/  settings/     each: .tscn + .gd
  network/      net.gd  room.gd
  shared/       materials/  state.gd  events.gd
  audio/        music/  sfx/
  addons/       pinned, vendored third-party code
  tests/
```
Single-player games drop `network/` and `room/`. Other game types adapt the tree: see `architecture.md`.

**Rule.** `ARCHITECTURE.md` always has (a) one line per folder and (b) a "where do I find X" table.

**Example: where-do-I-find table**
```
| I want to change...            | Open                                  |
|--------------------------------|---------------------------------------|
| how a player moves             | characters/players/player.gd          |
| what happens in shop 1         | levels/mall1/shops/shop1/shop1objs.gd |
| room codes / joining           | network/net.gd                        |
| the lobby screen               | ui/room/room.gd                       |
| visual implementation          | ART_DIRECTION.md, STYLE_BIBLE.md, shared material families |
```

### Environments: authored by default

**Rule.** Every environment, level, room, layout and fixed place is made in Blender (or other 3D modelling), with the engine's own environment tools, or both. Do not generate fixed geometry in runtime scripts; see the documented per-seed exception below. This holds for Godot and Unity, and the same principle holds for Unreal and any other engine.

| Engine | The environment is made of |
|---|---|
| Godot | Saved `.tscn` scenes of named nodes; one instanced sub-scene for every repeat; `GridMap` + `MeshLibrary` for tile-built 3D; Terrain3D for terrain (`resources.md`); CSG for blockout only |
| Unity | Scenes; prefabs and prefab variants; Terrain; ProBuilder; Tilemaps; scene management (additive loading) for streaming |
| Unreal and others | The engine's own level tools: levels, level instances, landscape or the equivalent |
| Any | A model made in Blender and exported (`assets.md` section 5), placed as an instance |

Screens (menus, HUD) use editable saved scenes, prefabs or native markup/components appropriate to the engine or web stack, with shared styling. Dynamic layout and data-driven widgets are valid.

**Procedural and random levels are still allowed, as scene generation.** A generator picks and places instances of authored scenes or prefabs (rooms, tiles, props) at spots it computes. For authored kits it does not build walls, floors or props node by node or mesh by mesh in code: no loops of `MeshInstance3D.new()`, `CollisionShape3D.new()` or `CSG*.new()`, no `ArrayMesh` or `SurfaceTool` for level geometry (Unity: no `GameObject.CreatePrimitive` loops or `new Mesh()` for level geometry). A seed or noise may decide *where* things go; it does not make the things. Baking a heightmap offline and importing it into the terrain tool is fine.

**Exception.** Truly per-seed geometry that no authored piece can express (a voxel world, say) needs a DECISIONS row saying why. Name the row (`D-###`) in the header of every file that builds geometry. `check_project.py` flags files that build many nodes or meshes and name no such row.

**What the game shows, the editor shows.** Open the level scene and you see the level. What exists only per match (items, players, shops dealt into slots) may be absent from the editor, but each such part is listed in `ARCHITECTURE.md`. Tunables sit on the nodes (`@export` or serialized fields); styles live in a Theme or shared materials, not in code.

**Baked structure and node-based decor.** Fixed structure may be baked meshes (modelled in Blender, or baked by the engine). Decoration and swappable pieces are nodes or prefabs, so an update or event can change them. The exact rule for that split is still being developed and will be added here later. Until then, choose per project and log the choice in `DECISIONS.md`.

**The acceptance test: is a scene "editable"?** A saved `.tscn` or prefab alone does not pass: saving a tree that a script built gives automatic names such as `@Node3D@1435` on most nodes, and a builder script left on it builds everything a second time on load. An environment is done when all of these hold:
1. **Readable hierarchy.** Named nodes in groups a person can read (for example `Structure/`, `Props/`, `Lights/`). Baked structure may be one named node or a few: what matters is that every part has a plain name and a place. No parent holds hundreds of anonymous siblings. No node has an automatic name.
2. **Repeats are instances.** A bench, a shelf unit, a stall, a button is one sub-scene or prefab, so one edit reaches every copy.
3. **Tunables on the nodes, styles in the Theme.** Values a person would change are `@export` (Unity: serialized) fields on the scene. Exception: a constant that tools read without instancing the scene stays a `const`.
4. **Every part is classed.** (a) Fully editable nodes. (b) Movable but baked: a mesh or resource you can move or replace, not reshape. (c) Stays code, with the reason. Class (c) is for what is per match, host-derived or rule-dependent, never for fixed layout unless a documented exception genuinely requires it.
5. **The editor shows what the game shows.** A part built at run time has an editor stand-in: saved nodes, a short `@tool` preview, or a plain placeholder. A `@tool` script touches no autoload (autoloads do not exist in the editor).
6. **No tape.** Once a scene is the source of truth, its builder code is deleted in the same change. No second copy, no "children already exist" guard.
7. **Nothing breaks.** Determinism between players, ids and names that other code reads, and every gate still pass.
8. **Proof.** The same pictures from the same views as before, the gates, and a human opening the scene in the editor.

---

## 7. Code organization (files)

**Rule.** One compact script per trackable category of objects, containing everything about it
(behavior and physics). `shop1objs.gd` holds shop 1's objects; `vehicles.gd` holds all vehicles.

**Rule: shared global seams.** Up to three global seams exist (autoloads in Godot); local components may be split when warranted by section 8:
- `net.gd` (**Net**): networking. Changes often and everything touches it.
- `state.gd` (**State**): game phase, scores, player list.
- `events.gd` (**Events**): a signal bus for "something happened" messages between categories.

Everything else is plain, self-contained scripts or local components; no additional global singleton is required. **Repetitive logic is allowed to repeat.** Object physics in
`shop1objs.gd` and `shop2objs.gd` may look alike; each carries a comment naming its sibling.

**Graduation rule (the rule of three).** Logic repeated twice stays repeated, with a comment naming its sibling. When the same logic, or the same fix, reaches a third sibling, it has proven it
changes often and is linked to others: merge it. Promote it to a seam, or into the one script that owns that kind of work, and log it in `DECISIONS.md`.

**Mini diagram**
```
mall1.gd ──spawns──▶ shop1objs.gd, shop2objs.gd      (level connects its shops)
   │                         │
   └──── Events (signals) ◀──┘      Net (all multiplayer)      State (phase, score)
```

**Example: header comment on every script**
```gdscript
# shop1objs.gd - Shop 1: shelves, carts and breakable props.
# WHAT:      all physical objects inside Shop 1 and how they react to hits.
# TALKS TO:  mall1.gd (spawns this), Events (emits "item_broken").
# EDIT HERE: `break_force` at the top; the hit rules in `_on_hit()`.
#            (shop2objs.gd breaks the same way: keep in sync by hand.)
```

---

## 8. Code style (minimal code, by default)

Every game's code follows the minimal-code way. The aim is not the fewest characters. It is the fewest **files, functions, indirections and concepts**, written plainly, so a stranger can open one file, read it top to bottom, find the bug and change it without learning the rest of the project. These rules replace the old hard caps (about 20 lines a function, 300 a file).

Agent code fails in predictable ways, and each rule below answers one:
- It **splits everything** (a file per idea, a function per step): the reader jumps around and memorizes.
- It **patches symptoms** (wrappers, retries, flags, "v2" copies): the real flaw stays and the code piles up.
- It **abstracts early** (generic helpers, config for one use): the wrong abstraction costs more than copy-paste.
- It **golfs** when told to be short: small but unreadable.
- It **writes new code** when the answer was already in the engine or the project.

**The ladder.** Before writing a line, take the first rung that works:
1. **Engine built-in** (nodes, `move_and_slide`, `Tween`, `AnimationPlayer`, `MultiplayerSynchronizer`; the language and its standard library).
2. **Extend what already exists** in this project. Read the current file first. Prefer editing a function to adding one.
3. **One vetted dependency**, pinned in `TOOLCHAIN.md`, only if it replaces more than about 50 lines you would otherwise write and maintain.
4. **Short custom code**, in the place where it is used.

**File rule.**
- One file until it hurts. Split only for a different screen or scene, or a different *kind* of work (UI, data, network, one category of objects). Never split for tidiness. Never create `utils`, `helpers`, `common`, `misc` or `services`.
- A file around 300 lines is a prompt to ask "is this two kinds of work?", not a limit. If yes, split along that line.
- Keep a file's pieces in the order a reader meets them: tunables at the top, then logic, then wiring at the bottom.

**Function rule.**
- Make a function only when the same logic is used twice or more and a fix must reach every copy, or one function would be too long to read straight down. Never make one just to name a step: a comment does that.
- A function does a whole job from input to result. Not three functions for "fetch", "clean" and "format" of one task.
- About 30 lines is comfortable. Longer is fine if it reads straight down without a maze of branches.
- **Rule of three:** repeated twice, leave it and add a comment naming the sibling. Repeated three times, merge it (§7 says where it goes).

**No tape.** Tape is anything added on top of a problem instead of fixing it: a wrapper that adapts another function; a timer or `await` to dodge a race; a flag that suppresses a bad state; a `try` that swallows an error; a second "fixed" or "v2" copy; a helper that undoes what another did; a comment saying "workaround" or "hack". When one appears, stop, find the root cause and change the original so the problem cannot happen. If a workaround is unavoidable (an engine or addon bug), keep it to a few lines, in one place, with a comment saying what it dodges and when to delete it.

**Readable by any brain.**
- Plain names that say what a thing *is* (`remaining_tries`, not `n2`). No tricks that need explaining.
- Few things alive at once: few variables, shallow nesting (early `return` or `continue` over deep `if`), no hidden state.
- A **header comment** on every script: `WHAT` it does, `TALKS TO` what, `EDIT HERE` for the things people change most (§7 has an example).
- Comments explain **why**, not what. Tunable numbers and lists sit at the top, named (`@export` variables in Godot), never buried in logic.
- No config, plugin system or interface for something used once. Add it when the second use arrives.
- Type function signatures and `@export` variables; infer the rest with `:=`.

**Do not golf.** Short is a side effect of simple, never the goal. If cutting lines makes code harder to read (nested ternaries, chained one-liners, regex puzzles), keep the longer version.

**Kept from the architecture.** Max 3 autoloads (the seams in §7). Max one level of inheritance. No custom base classes and no design-pattern frameworks.

**Exception.** A feature whose nature demands otherwise (an engine API that forces a class, a long generated table, a protocol with its own length) says why in its `DECISIONS.md` row and names the file in that file's header.

**Self-check before saying "done".**
- [ ] Could a newcomer find where to change X by opening **one** file?
- [ ] Is there a function used exactly once whose body could just sit where it is called?
- [ ] Is there a new file that is not a new screen or a new kind of work?
- [ ] Is there a wrapper, flag, delay, swallowed error or duplicate that is really a patch? Fix the cause instead.
- [ ] Is there an existing function or feature I should have extended instead of writing new?
- [ ] Did I run it and see it work (not just parse or lint)?
- [ ] Did I keep it plain, not clever?

**Report.** End with two lines: the **files and lines** you produced, and **why any split exists** (which rule it falls under). If existing code breaks these rules, say so briefly and offer to simplify. Do not rewrite it unasked.

**Example: bad vs good**
```gdscript
# BAD: many instructions, little work, abstraction nobody asked for
class_name AbstractInteractableFactory extends RefCounted
func create(kind: StringName, ctx: Dictionary) -> Node: ...

# GOOD: shortest thing a careful beginner would write
@export var speed := 6.0
@export var jump_force := 7.5

func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity += get_gravity() * delta
	elif Input.is_action_just_pressed("jump"):
		velocity.y = jump_force
	var dir := Input.get_vector("left", "right", "forward", "back")
	velocity.x = dir.x * speed
	velocity.z = dir.y * speed
	move_and_slide()
```

---

## 9. Networking and backend

**Rule.** Pick the networking mode by the game's needs, not by habit. All networking code lives in `net.gd`.
The decision table, free options, and tested code are in `networking.md`. "Peer to peer" for friend games
means a **host-authoritative listen server**: one friend hosts, others join with a room code, clients send
intents and the host decides truth.

---

## 10. Budget

**Rule.** Total cost is $0. No paid APIs, no hosted servers, no per-seat tools, no asset purchases.
Where a free tier is used, `TOOLCHAIN.md` records the limits so nobody is surprised. If a feature cannot be
done for $0, the agent says so and offers a $0 alternative (e.g. LAN/VPN play instead of a relay).

---

## 11. Edge cases

**Rule.** For every mechanic, the agent writes down what a hostile, clumsy, or unlucky player could do and
handles it. Generic list below; `genres.md` adds per-type lists.

**Always-on checklist**
- Player falls out of the world, clips into a wall, or gets stuck (kill plane + respawn point).
- Input spam, simultaneous inputs, held keys across scene changes, alt-tab mid-action.
- Pause, resize, window lose-focus, controller unplugged.
- Two players do the same thing at the same tick (grab the same item).
- Object destroyed while carried, or leaves the playfield.
- Round ends while something is mid-animation or mid-throw.
- Quit/disconnect at any moment (including host).
- Empty room, full room, join after the game started, duplicate player names, very long names.
- Restart loops: second playthrough must behave like the first (no leftover state).

**Example: logged edge case** (in `DECISIONS.md`)
```
D-012  Two players grab the same crate -> host grants to the first request received,
            second request is ignored (no error). Tested with 2 instances.
```

---

## 12. Quality gates ("bug-free")

You cannot instruct "bug-free". You can require evidence. A feature is not done until all pass:

| Gate | What | How |
|---|---|---|
| **G1 Boots** | Headless start with zero script errors | `scripts/gate_boot.sh` (see `qa.md`) |
| **G2 Runs and is seen** | Game launched, key screen observed, screenshot kept | Godot MCP `run_project`, screenshot in `_project/evidence/` |
| **G3 Logic tests** | Rules with numbers or state have tests | GUT headless |
| **G4 Multiplayer** | Two real instances connect and play a round | `qa.md` two-instance script (if net mode isn't "none") |
| **G5 Edge cases** | The §11 checklist plus the genre list, each ticked or logged | `qa.md` |

A parse check is not a run. A passing test does not prove a menu is on screen.

---

## 13. Decisions and questions

**Rule.** Classify every open question:
- **Expensive to reverse** (core loop, camera, visual style, networking mode, target platform, player count):
  **ask the user.** Offer 2-3 options with one-line trade-offs and a recommendation.
- **Cheap to reverse** (a color, a key binding, a timer length, a prop's placement): **decide, and log it.**

**Example: `DECISIONS.md`**
```
D-004  Round timer = 180 s.   Reason: fits 10-min session with 3 rounds.   Reversible: yes (1 constant).
D-005  Host leaves -> room closes, everyone returns to menu.   Reason: host migration too costly for $0 scope.
```

---

## 14. Definition of done

A game is complete when: the vision doc's goal can be reached and lost from a fresh launch; all five gates
pass; `CREDITS.md` covers every external asset; `ARCHITECTURE.md` matches the folders; every environment passes the §6 acceptance test; a friend who has never
seen the game can play a full round without help.

---

## 15. Human handover

The reviewer may be new to the engine. Deliver: a root `README.md` (what it is, how to run, how to play,
the folder map), `ARCHITECTURE.md`, header comments on every script, and a 5-line "how to add a new X"
recipe for each repeatable content type (new shop, new level, new enemy).
