# Walkable real places

Use this when the brief asks for a real location, a measured reconstruction, or a world judged against photographs and field recordings. In a prompt, include the decisions, uncertainties and acceptance tests below. In a build, collect evidence on the route. Skip irrelevant sections for a fixed view or a fictional setting.

## Set the claim

- Name the boundary, capture date or period, weather, player height, travel modes, accessible interiors, target machine and display. Distinguish a visual study, a playable district and a surveyed replica. State what the reference cannot show, including unseen streets and untested interactions.
- For each important landmark record the evidence, source date, coordinate or camera station, reuse terms and confidence. Mark features **measured**, **inferred** or **invented**. Keep inferred façades and interiors separate from survey claims. A reference image can guide proportions without conferring texture rights.
- Establish a repeatable route from an open view through an occluding corner, a shaded passage or doorway and back. Include a fast crossing of a streaming boundary. Save camera positions, heading, lens or field of view, time and weather. Record matched views at each station before detail work. Include the exact point where occlusion first hides the source around the corner.

## Choose the delivery path

Preserve an existing engine or a user choice. For a fresh high-end desktop city, try Unreal Engine 5 first. Build the custom systems where local street rules, inspection or generation need them. Compare options on the same short route and hardware. Choose a new runtime only when a measured requirement justifies its rendering, tools, streaming and audio costs.

| Situation | First experiment |
|---|---|
| Unreal, large district | Establish the [level origin and projection](https://dev.epicgames.com/documentation/en-us/unreal-engine/georeferencing-a-level-in-unreal-engine). Inspect [City Sample](https://dev.epicgames.com/documentation/unreal-engine/city-sample-project-unreal-engine-demonstration?lang=en-US) for partitioning and distant proxies. Test World Partition and HLODs on a turn. Compare Nanite on suitable dense surfaces, Lumen and shadow options with a cheaper baseline on the target GPU. |
| Unity | Keep the existing pipeline. For a new high-end desktop target test HDRP, or URP when device reach and budget lead. [Compare target support](https://docs.unity.com/en-us/engine/6000.0/manual/render-pipelines/choose-a-render-pipeline/pipeline) before selecting. Stream additive scenes and check seams in reflections, lighting and collision. |
| Browser, Godot or an existing custom engine | Start with one tiled route and real controls. Load adjoining cells ahead of the player, profile memory on reload and simplify the distant skyline. A short browser concept should name its actual walkable bounds. |

## Make the evidence visible

1. Set units, north, projection, height datum and a local origin. Check a known distance, a second nonparallel dimension and a height. Compare against independent checkpoints, record errors in metres and state the precision of the source. Choose tolerances appropriate to that source.
2. Fit streets, kerbs, grades and landmarks before decoration. Bake sourced footprints and artist overrides into inspectable cells with stable IDs. Keep measured geometry constant across saves. Vary only approved details such as parked vehicles, occupancy or weather. Track generator version and exceptions.
3. Use local evidence for drainage, crossing paint, door recesses, shop shutters, sign scripts, cable supports, repair patches and wear paths. Inspect edges from the side. Separate navigable surfaces, collisions and entrances from scans or splats. Validate steps, vehicle clearance and accessible routes with the actual controller.
4. Prefer a rights-cleared, unclipped HDR panorama matched to time and weather. A [library HDRI](https://polyhaven.com/hdris) can be a labeled proxy. Record rotation and horizon. Calibrate exposure and white balance using a neutral target where available. Match one direct sun to the reference shadows. Check a neutral surface, a reflective object and a shaded wall for double lighting or crushed detail. Use local reflections indoors and build nearby geometry for parallax. A [backdrop](https://dev.epicgames.com/documentation/en-us/unreal-engine/hdri-backdrop-visualization-tool-in-unreal-engine) suits a look test. Check the playable sky separately. Treat display HDR as an independent output test.
5. Build sound from authorized location recordings or clearly marked substitutes. Separate broad ambience from discrete traffic, mechanical sources and foot contacts. Match speed, surface, direction, distance, engine load and variation. Follow a passing source around a corner and through an opening. Tune [attenuation, obstruction and sends](https://dev.epicgames.com/documentation/unreal-engine/sound-attenuation-in-unreal-engine). Compare direct and reflected paths, doorway fades, loop seams, transient headroom and voice limits. Check headphones and speakers separately where available. Record any device or listening tests still outstanding.

## Compare the result

Run the same inputs and camera stations before and after the change with matching FOV, exposure and output resolution. Pair the original source, previous build and new view. Include a sideways move to reveal flat detail, a reversal across the cell seam, and a repeated walk after reload. Record the largest mismatches and the next correction.

For each run keep build ID, device, resolution and upscaling, CPU and GPU frame-time percentiles, worst streaming hitch, peak memory and A/V contact offset. Separate storage for the generator, source data, assets, delivered build and runtime cache. A rendered fly-through proves the view only. Report controller traversal, sound playback, inaccessible space and unmeasured fidelity separately.
