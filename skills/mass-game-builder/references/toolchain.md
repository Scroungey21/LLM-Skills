# Toolchain: vetted, with verdicts

Dated **October 2026**. Before pinning in a new project, re-check: latest stable Godot, each tool's last release, and any free-tier limits.
Pin the result in `_project/TOOLCHAIN.md`; agents read that, not this file, afterwards.

## Contents
1. Adopt
2. Use with care
3. Idea sources only
4. Rejected
5. Install commands
6. Engine choice

## 1. Adopt
(More resources, with licences, sizes and verdicts, are in `resources.md`.)

| Tool | Role | Why | License |
|---|---|---|---|
| **Godot 4.x** (4.7.1 stable as of this date) | Engine | Free, no build step, GDScript is beginner-readable, text scenes diff well, built-in multiplayer | MIT |
| **Godot MCP** (`Coding-Solo/godot-mcp`, about 5.6k stars) | Lets the agent launch the editor, run the project, read debug output, create scenes, add nodes | Closes the feedback loop (G1/G2) | MIT |
| **Blender MCP** (`ahujasid/blender-mcp`, about 12k stars) | Lets the agent run Python in Blender and build assets | The custom-asset pipeline | MIT |
| **GUT** (9.x for Godot 4) | Test runner | GDScript-first, headless CLI | MIT |
| **Kenney, Quaternius, KayKit, Poly Haven** | Free asset sources | CC0, consistent low-poly styles | CC0 |
| **Python 3 + this skill's scripts** | Scaffold, standards checker, gates | Deterministic checks | - |
| **Terrain3D** (`TokisanGames/Terrain3D`, v1.1.0-stable of 2026-10-30, Godot 4.5 to 4.8+), only when the game has open terrain | Editor-sculpted terrain saved as region data: an authored environment, not a script. GDExtension, install from AssetLib or the release zip into `addons/`, pin the tag, log it in `CREDITS.md`. Skip it for indoor or modular levels (use Blender models or `GridMap`) | MIT |

## 2. Use with care
| Tool | Condition |
|---|---|
| Poly Pizza / Icosa / Sketchfab | Mixed CC0 and CC-BY: filter to CC0 or log the credit |
| Mixamo | Free with an Adobe account; ship animations inside the game, do not redistribute raw files |
| `awesome-gamedev-agent-skills` (79 skills, v2.0.0, Apache-2.0, version-pinned to Godot 4.7) | Optional companion for engine API detail (`godot-gdscript`, `godot-multiplayer`, `godot-gdscript-headless-testing`, `create-game-assets`). This skill governs structure, style and environments; if a companion skill disagrees (for example `procedural-gen` or a skill that builds terrain or meshes in code), this skill wins. Sizes and the pick list: `resources.md` |
| Tailscale / ZeroTier free tiers | VPN overlay for reaching hosts; check current device limits; players install a client |
| Hyper3D / Rodin (via Blender MCP) | Needs an API key; check current quota; mesh style rarely fits. Off by default |
| gdmutant (mutation testing) | Optional, once tests exist |

## 3. Idea sources only
| Tool | Why not adopted |
|---|---|
| **Claude Code Game Studios** (49 agents, 74 skills, about 25k stars) | Its own measurement found a 30-document process ranked last on play quality against a one-page brief, with no gain in handover. Borrow: run-and-look evidence, path-scoped coding rules, design-before-code discipline. Skip: the agent hierarchy |
| **Genex Desktop** (open source, MIT) | Targets Three.js browser games, not Godot. Reconsider only if the user chooses a web-first engine |

## 4. Rejected
| Tool | Reason |
|---|---|
| Scenario's API-backed generation (images, video, audio, 3D through the Scenario MCP) | Needs an account and spends credits (pricing not verified, so treated as paid): fails the $0 rule unless the user accepts a logged exception. Its free local expert skill families (Blender, Godot, Unity, Unreal; MIT) are separate: see `resources.md` |
| Tailscale GDExtension P2P | Early, single-platform (Linux working) at time of review |
| Steam P2P / lobbies | Developer fee and store lock-in; only if the user decides to ship on Steam |
| Dedicated server hosting, relay services, paid asset stores | Break the $0 budget |
| Unity / Unreal | C# / C++ toolchains, heavy projects, harder for a non-engine reviewer to navigate. Choose only if the user insists |

## 5. Install commands
```
# Godot MCP (Claude Code). Set GODOT_PATH if the editor isn't found automatically.
claude mcp add godot -e GODOT_PATH=/path/to/godot -- npx @coding-solo/godot-mcp

# Blender MCP. Then in Blender: Edit > Preferences > Add-ons > install the add-on, enable "Interface: Blender MCP",
# press "Connect to Claude" in the sidebar. Run only ONE MCP server instance (not Cursor and Claude Desktop together).
claude mcp add blender uvx blender-mcp        # prefix with DISABLE_TELEMETRY=true to opt out of telemetry

# Optional companion skills
npx skills add gamedev-skills/awesome-gamedev-agent-skills
```
Godot MCP needs Node.js 18+. Blender MCP needs Blender 3.0+ (4.x recommended) and `uv`.
The Godot MCP's scene tools cover creating scenes, adding nodes, loading sprites, exporting MeshLibraries and UID updates (Godot 4.4+);
for everything else the agent edits `.tscn` / `.gd` text files directly.

## 6. Engine choice
| Situation | Engine |
|---|---|
| Default (any 2D or 3D game, desktop, friends multiplayer) | **Godot 4 + GDScript** |
| Must run instantly in a browser with no export step, tiny scope | Three.js or Phaser (then Genex Desktop and the web-engine companion skills become relevant); the folder/code standards still apply, networking is WebRTC/WebSocket |
| User already has a Unity/Unreal project | Continue there; apply folder, seam, gate and asset rules unchanged (they are engine-neutral), but the templates and scripts here are Godot-specific |
