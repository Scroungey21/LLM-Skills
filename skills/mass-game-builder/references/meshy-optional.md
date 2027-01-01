# Optional Meshy workflows

The builder works on its own. Use a Meshy module when it helps answer a specific art or engineering question. A small bug fix, controller binding or layout adjustment can stay entirely in the game project. No setup, sign-in or asset download is part of loading this builder.

## Find the module

1. If a local library exists, look in the LLM Skills repository under `Meshy/INDEX.md`. From a source checkout that is `../../Meshy/INDEX.md` relative to the builder folder. An installed copy may also use a user-provided `MESHY_SKILLS_HOME` directory, or the matching installed skill by name.
2. The index links every available module to its own SKILL.md, description and source. To search locally, run `python find.py vehicle` from the Meshy folder or use the editor's text search on INDEX.md. Use `inventory.json` for structured lookup. Open only the module relevant to the current step.
3. If the library, an add-on or a suitable module is absent, continue with the built-in modeling, engine and test tools. Explain a missing dependency only when it affects the requested result. With a specific request for Meshy, distinguish the local Blender workflow from online generation. A local skill alone grants no upload, account, license, payment or download permission.

## Choose by problem

| Problem | Useful modules | What to learn or improve | Native alternative |
|---|---|---|---|
| A car panel looks flat or a highlight hides a crease | `blender-product-polish`, `turntable`, `art-direction-rulebook` | A fixed studio rig exposes reflection breaks along long curved panels. Separate clear coat, brushed metal, rubber and glass. Walk the reflection across body seams. | Use a fixed strip light and orbit a copy in Blender or the engine. |
| A detailed cockpit reads like molded plastic | `blender-product-polish`, `polyhaven-material-swap`, `polyhaven-texture-apply` | Keep the original UVs, normal and packed material maps. Check leather pore scale, fabric sheen, shallow stitches and instrument readability at arm’s length. Use already licensed textures where available. | Tune roughness and tangent-space normals by material. Inspect both eyes in VR. |
| Complex moving models, rigs and interactive props | `blender-toolkit`, `animation-export-check-for-blender`, `turntable` | Check scale, origins, contact points, silhouette, motion extremes and export consistency. Preserve sockets for suspension, doors, hands and animation. | Use the existing export checker and sample full-range poses in-engine. |
| A world needs cohesive detail or modular scenery | `blockouts-from-reference-for-blender`, `whitebox-to-modular-scene`, `stylized-foliage`, `polyhaven-scene-builder` | Start with playable scale and sight lines. Build a small reusable kit. Match pivots, seams, UV scale and weathering. Check repeated loops, distant silhouettes and wind at speed. | Use an instanced kit, local materials, LOD transitions and a fixed route capture. |
| Dense effects obscure the player, rhythm cues or hazards | `game-vfx-flipbook`, `gameplay-safe-lighting`, `mobile-render-perf` | Separate anticipation, hit and decay. Test brightness, duration, depth, transparency overdraw and reduced-motion behavior with several effects overlapping. | Use native particles, a shader and an emitter budget. Compare GPU captures in the same scene. |
| A specific renderer loses detail or frame time | `shader-compatibility-for-threejs`, `urp-render-graph-passes-for-unity`, `hdr-vfx-recoloring-for-unity`, `mobile-render-perf` | Choose only an applicable renderer. Check color space, render order, post effects, culling and device limits. | Use the target engine profiler and GPU frame debugger. |
| A player needs to see a design change | `turntable`, `slow-zoom`, `crane-shot`, `dolly-rotate`, `blender-threejs-export` | Compare matched lenses, view angles and motion. Include a gameplay view because studio lighting can hide problems. | Use the engine's replay and a pair of captures. |
| The user explicitly asks for a new generated concept | `meshy-3d-generation`, `image-to-3d`, `multi-image-to-3d`, `meshy-cli` | Separate concept exploration from production files. Verify input rights, privacy, account, credits and cost before any service call. | Use an existing mesh or a local blockout. |

## Refine existing work

- First isolate a copy. Record the baseline mesh, triangle count, hierarchy, material slots, UVs, pivots, collision, lighting and camera. Keep a known-good playable version. Choose the smallest change that addresses the issue.
- For a material pass, retain geometry and maps. The generic glossy product preset can disconnect normal and roughness inputs. Adapt it per surface. Check highlights on moving panels, gauge contrast and reduced-resolution samples. For geometry defects, use a targeted topology or clearance repair and rerun the relevant mechanical tests.
- For large environments and dense effects, first try a short section with a fixed camera route, time of day and input. Compare median and p95 frame times, memory, draw calls and overdraw. Check the largest simultaneous effect and the weakest target device. VR needs a separate stereo pass.
- Give the player before and after views, trade-offs and a way back. Identify whether each result came from Blender, an engine capture or an online service. Keep only improvements that survive the side-by-side check. Follow the project’s instructions about screens, approvals and delivery.
