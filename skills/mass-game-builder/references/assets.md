# Assets: style, sourcing, Blender, and the lineup gate

Read this when choosing a visual style or adding any model, texture or sound.

## Contents
1. Choosing the style (ask the user; recommend one)
2. The shared look: palette and shader
3. Sourcing order and the license ledger
4. Making custom assets with Blender MCP
5. Blender to Godot (glTF) rules
6. Rigging and animation
7. The lineup gate
8. Audio
9. 2D games

## 1. Choosing the style
Read `art-direction.md` and reuse the approved direction. Ask only about consequential missing decisions; offer distinct options when requested or record reversible assumptions. No default visual genre or reference-game imitation. Record intent in ART_DIRECTION.md and technical implementation in STYLE_BIBLE.md.

## 2. The shared look: material families and light
- Establish material groups, texel density, colour/value range, roughness, texture filtering, wear and scale. Palette atlases, painted textures, PBR and bespoke materials are valid when the direction calls for them.
- Reuse shaders and material instances where they fit; separate surface, foliage, skin, water, fog and effects when their behaviour differs. Do not force a second material to use a shader that cannot express its intent.
- Establish a neutral inspection light and the actual gameplay light; compare under both. For dark worlds calibrate near readability, transition and far cutoff after tone mapping, including sky, particles and reflections (SKILL.md field test A).
- The bundled toon shader is an optional sample, not a default. Verify chosen materials in a rendered lineup, not a rendererless parse check.

## 3. Sourcing order and the license ledger
1. Engine primitives (CSG boxes, capsules, spheres) for blockouts only, saved as scene nodes and replaced by a Blender model or an authored scene before the level counts as done. A simple prop is a saved scene of primitives, never a script that builds them.
2. **CC0 packs** in the style: Kenney (very wide, blocky), Quaternius (many animated characters), KayKit (dungeon kits, characters), Poly Haven (textures/HDRIs).
3. Poly Pizza / Sketchfab filtered to **CC0**.
4. **Blender MCP** custom builds for anything missing.
5. Generative AI services: last resort. They usually break the style (high poly, mismatched textures) and often need paid credits.

Packs in different styles still clash. Choose one pack family as the base (e.g. Kenney) and fill gaps from the same family first.
Calibrate incoming textures, material response, scale and colour to the approved anchors (step 2).

License ledger rules (`_project/CREDITS.md`, see `standard.md` section 4): every asset logged on entry; CC0 preferred; CC-BY only with
the credit written; anything else rejected. Packs such as Quaternius may not be re-sold or redistributed as a standalone pack: ship them inside a game only.

## 4. Making custom assets with Blender MCP
Blender MCP (`uvx blender-mcp` + the Blender add-on, Connect to Claude) lets the agent run Python in Blender and read the scene.

Workflow per asset:
1. Read `STYLE_BIBLE.md` (poly budget, proportions).
2. Choose modelling techniques for the silhouette and budget; sculpt, retopologize, bevel, boolean or subdivide as appropriate. Keep an editable source and inspect topology, normals and deformation.
3. Check the triangle count against the budget (`len(obj.data.polygons)` after triangulating).
4. UV unwrap with consistent density, padding and orientation. Use palette swatches, atlases, baked maps or painted textures as approved; check grain scale, seams and mip bleeding.
5. Add collision meshes named with Godot suffixes (section 5).
6. Export `.glb` into the owning category folder (`levels/mall1/shops/shop1/models/`).
7. Place it in the lineup scene and compare. Reject and redo if it does not fit.

Prompt pattern that works: "Build `shelf_long` from boxes, 1.2 x 0.4 x 2 m, max 300 tris, UV to swatches 3 and 7 of
palette.png, add `shelf_long-col` as a single box, export glb to <path>."

**Environments are modelled too.** Levels, rooms and fixed places are built in Blender in pieces that fit the level scene (a wall run, a floor, a kit piece), exported as `.glb` into the owning category folder, and placed in a saved scene as instances, or made with the engine's own environment tools (`standard.md` section 6). Use authored geometry by default; only documented per-seed geometry exceptions follow standard.md section 6. Geometry Nodes inside Blender is fine: it is Blender modelling, and its result is exported.

Poly Haven integration in the MCP is for HDRIs and textures; leave it off unless the style bible allows realistic textures.
**Hyper3D/Rodin generation is off by default**: it needs an API key and produces meshes that rarely match a low-poly style.
Set `DISABLE_TELEMETRY=true` when launching the MCP server.

## 5. Blender to Godot (glTF) rules
- Export **.glb** (binary glTF).
- Scale: 1 Blender unit = 1 meter. Apply scale and rotation (Ctrl+A) before export.
- Origin at the base center of the object so it sits on the floor when placed at y = 0.
- Collision: separate simple meshes named `<name>-col` (collider plus visible mesh), `<name>-colonly` (collider only),
  or `<name>-convcolonly` (convex collider only). Never collide on the visual mesh.
- Characters: forward axis -Z in Godot terms; test by dropping the model in a scene and rotating the node, never fix it by guessing.
- Preserve named material slots and textures where needed; map them to project material families and verify exported normals, tangents and texture colour space.

## 6. Rigging and animation
- Prefer pre-rigged CC0 characters (KayKit, Quaternius, Kenney) and keep their skeleton so their animations work.
- Mixamo animations (free with an Adobe account) retarget onto humanoid rigs: use them inside the game, do not redistribute the raw files.
- Simple-geometry characters (capsule + eyes) do not need a skeleton: animate with `AnimationPlayer` or `Tween` squash/stretch and rotation.
- Choose complete action transitions and contact poses for the actual verbs; verify rig rest axes, weight painting, IK poles, gait and interrupted actions using motion-and-interaction.md.

## 7. The lineup gate
`_project/lineup.tscn`: an empty scene with the shared light and one row per category (characters, props, environment).
Every new asset is added and a screenshot saved to `_project/evidence/lineup-<date>.png`. Ask: coherent material response and colour? same scale? same
level of detail? same edge softness? If any answer is no, fix or reject before the asset is used anywhere.

## 8. Audio
- Follow audio.md for recorded source acquisition, rights and the explicit synthesis exception.
- Use Master, Music and SFX as a simple starting layout; separate voice, ambience and spatial buses when needed. Provide appropriate settings.
- Design duration, dynamics and texture to match the approved audio direction. Log every file in `CREDITS.md`.
- Never auto-play loud audio at startup; web builds need a click before sound.

## 9. 2D games
Same gate, different tools: choose one pixel scale (e.g. 16 px tiles), one palette, no rotated sprites if pixel art, import with nearest-neighbor
filtering, and use Kenney 2D packs (CC0) as the base. Blender is optional; use any free pixel/vector editor and export PNG/SVG.
Add sprite sheets to the lineup scene exactly like 3D assets.
