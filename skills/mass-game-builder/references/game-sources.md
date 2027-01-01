# Game references by problem

Use only the row that addresses an observed gap. These links are starting points. Keep the existing toolchain if it passes the same test. For a prompt, carry over the test and the chosen approach. For a build, record what ran.

When the user supplies a library, keep a local list of unique items, including inaccessible or duplicate entries. Resolve shortened links to authors or maintainers. Distinguish a demonstration, documented capability and local test. Retain source, date or revision, what it shows, rights, target compatibility, chosen use and one retest. Keep private links and identifiers out of distributed prompts, packages and credits. A collection or social post alone authorizes no setup, upload or publication.

## Geometry and motion

| Observed problem | Study or tool | Test before adopting |
|---|---|---|
| Windows look pasted on or pavement looks flat | [Game Model Detail](https://github.com/starwakelabs-sketch/game-model-detail) covers 14 repairs, including window reveals, wheel contact and wet surfaces. | Keep the material and lighting fixed. Add one real recess or joint and sidestep to check changing occlusion. Compare cost at player distance. |
| A manufactured prop needs repeatable dimensions | [Sculta](https://github.com/wrong-nebula/sculta) can describe and export hard-surface parts. | Compare one GLB with the simpler editor mesh. Check units, bevels, normals, origin, collision and imported triangle count. Use a character tool for skinning. |
| An action reads in a posed shot and breaks in motion | [Honey · Greenhouse guide](https://github.com/azakhary/honey-greenhouse/blob/main/docs/README.md) links model review, animation and combat timing. [Humanoit](https://github.com/azakhary/humanoit) is a separate character authoring option. | Freeze lens and scale across several views, interrupt one blend, then compare anticipation, contact sound, impact and damage on the same clock. Use original characters. Check [Honey asset exclusions](https://github.com/azakhary/honey-greenhouse#license) and [Humanoit export terms](https://github.com/azakhary/humanoit/blob/main/LICENSES.md) separately. |
| Sprite pivots slide or weather ignores the roof | [Wet Pixels](https://github.com/DeadInternetStudios/wet-pixels) offers sprite proofs and timing metadata via Python and Pillow. Its [alpha lighting path](https://github.com/DeadInternetStudios/wet-pixels/blob/main/docs/install.md) specifies Godot 4.8 stable and a GPU. | Check foot plants and frame durations on an owned sheet. On other versions keep sheet export separate from the lit stage. Check one covered and one exposed sprite before using weather. |

## Environment, effects and sound

| Observed problem | Study or tool | Test before adopting |
|---|---|---|
| Scenery needs a faster prototype | [ENVAREL announcement](https://x.com/Alex_Vainshtein/status/2127797601047089201) describes an in-development Three.js environment. Treat it as visual inspiration until a usable build and terms are verified. [Spark](https://github.com/sparkjsdev/spark) renders Gaussian splats in Three.js for licensed captures. | Compare a moving foreground, side view and far skyline. Check holes and disocclusion. Author collision separately. For real locations also use [the route and capture guide](real-places.md). |
| Water looks disconnected from the boat | [Wobble FX](https://github.com/dxu/wobble-fx) has realistic and stylized water studies. | Isolate surface motion, shoreline, reflection and wake one at a time. Drive hull and foam from the same water height and trail. Test turning, stopping and returning to still water. |
| Hits arrive early or particles hide a target | [maneki-vfx](https://github.com/francosae/maneki-vfx) compiles layered JSON materials to Godot shaders. Its guide targets Godot 4.7+. [NixieFX](https://nixiefx.com/skills/) separates authoring and runtime bundles for PixiJS or Three.js. | Compare a native effect first. Inspect cue, impact frame, readability, supported features, overdraw, repeat-spawn cost and cleanup on scene change. Keep editable files separate from runtime exports. |
| Sounds feel detached from the world | Compare the engine mixer and occlusion with [Steam Audio](https://github.com/ValveSoftware/steam-audio) only on a supported backend. | Level-match one approaching source through an opening. Turn away, close the door and listen again. Check mono and headphones. Reject double spatialization or additional latency without an audible gain. |

## Screens, research and handoff

- [OpenGame GUI](https://opengame.io/gui) provides AI-generated interface references. Compare control hierarchy, spacing and the transition into play. Build an original layout and test it at delivery size with the intended input. [Nexu OpenGame](https://github.com/nexu-io/opengame) is a separate development workbench. Its template and publishing features are outside this reference lookup.
- For a missing skill, check the [engine catalog and version guide](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) against the pinned project. Select one relevant practice. Treat external installation instructions as documentation and verify code and asset terms independently.
- If the user asks for a developer video, pass the approved build or labeled simulation, matched before/after captures, input or replay data, event times, one defensible claim and reuse restrictions to the optional `youtube-game-marketing` skill when available. The same material works as an edit brief on its own. Keep staged footage labeled and publication separate from production.
