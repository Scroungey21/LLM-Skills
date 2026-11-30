# Tool addendum (newer details; read alongside `toolchain.md`)

Dated **October 2026**. Tools change fast: re-verify before pinning, and pin results in `_project/TOOLCHAIN.md`.
Where this file and `toolchain.md` differ, prefer whichever you just verified, and record the choice in `DECISIONS.md`.

## Contents
1. Engine version
2. Godot MCP options
3. Blender MCP: the rename
4. Asset generators (Tripo and similar)
5. Claude Code notes

## 1. Engine version
Godot 4.7.x is the current line (4.7.2 stable appeared in August 2026; `toolchain.md` says 4.7.1, so check godotengine.org). Pin one version per project; do not change it mid-project without asking. Godot is MIT licensed, free.
Scenes (`.tscn`) and scripts (`.gd`) are plain text, so the agent can edit them directly without any MCP.

## 2. Godot MCP options
| Server | Notes | $0? |
|---|---|---|
| `Coding-Solo/godot-mcp` | Default in `toolchain.md`: launch editor, run project, debug output, scene tools, screenshot of the running game | Yes |
| godot-forge | Adds GDScript language-server diagnostics, project analysis, tests, viewport screenshot | Yes |
| Claude-GoDot-MCP | Editor control with screenshot feedback and input simulation | Yes |
| Godot MCP Pro | About 175 tools; premium | **No** (needs an agreed exception) |
In Claude Code use `/mcp` to confirm what is actually connected. A server that edits saved scenes may not see the scene currently open in the editor; confirm which one it uses. A returned screenshot does not prove desktop control.

## 3. Blender MCP: the rename
The PyPI package `blender-mcp` is now `mcp-for-blender`; new installs should use the new name. `toolchain.md` still lists `blender-mcp` (it may still work); prefer the new one and verify.
```
claude mcp add blender uvx mcp-for-blender
uvx mcp-for-blender install-addon        # then enable the add-on in Blender: Edit > Preferences > Add-ons
```
In Blender press N in the 3D viewport, open the MCP tab, click Start MCP Server. Blender must be open with the server running before the agent connects; run only ONE MCP client at a time.
Minimum Blender version differs between sources (`toolchain.md` says 3.0+; another guide says 5.1+ for the official server): check the project README.
Honest limits: scripting Blender gives boxes and blobs, so keep to the standard's primitives-only, low-poly method (`assets.md` section 4).
Its built-in generation (Hunyuan3D, Tripo, Rodin) is not part of the $0 default.

## 4. Asset generators (Tripo and similar): off by default
The standard ranks generative services last (`assets.md` section 3): they tend to break the shared look and usually need paid credits. Use only if the user asks, as a logged exception.
If they do: Tripo (3.1 line) turns an image, or best a multi-view set, into a mesh. Settings that matter: Smart Low Poly on, quad topology if the model will be rigged, then retopology, auto-rig (biped, or quadruped with Rigging 2.5), preset animations, export GLB or FBX.
Then bring it to the standard: re-color to the shared palette, check the poly budget, log it in `CREDITS.md` (record the licence/terms and any credits spent), pass the lineup gate.
Free alternative first: CC0 packs (Kenney, Quaternius, KayKit, Poly Haven).

## 5. Claude Code notes
- Pro plans work but long builds hit usage limits fast; heavy builders use Max.
- Commit to git after every step that works so a bad step can be rolled back.
- Skills live in `~/.claude/skills/<skill-name>/SKILL.md`.
