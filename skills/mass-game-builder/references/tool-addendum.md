# Tool addendum (only what `tools-godot.md` and `tools-general.md` do not say)

Dated October 2026. Re-verify before pinning; record the choice in `_project/TOOLCHAIN.md`.

## Blender MCP rename
The PyPI package `blender-mcp` is now `mcp-for-blender`. `tools-general.md` still shows the old name; prefer the new one for new installs and verify:
```
claude mcp add blender uvx mcp-for-blender
uvx mcp-for-blender install-addon        # then enable it in Blender: Edit > Preferences > Add-ons
```
In Blender press N in the 3D viewport, open the MCP tab, click Start MCP Server. Run only one MCP client at a time.

## Image-to-3D generators (only if the user asks)
They usually need paid credits, so using one is a logged exception to $0. With Tripo, prefer a multi-view image set, Smart Low Poly and quad topology for anything that will be rigged, then retopology and auto-rig, export GLB or FBX. Treat the result like any downloaded asset: match it to `ART_DIRECTION.md`, pass the lineup gate, add a `CREDITS.md` row with licence and credits spent.
