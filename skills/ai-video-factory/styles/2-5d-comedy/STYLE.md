---
id: 2-5d-comedy
status: ready
recipes: []
formats: [short-vertical]
---
# 2.5D comedy · drawn people in physical sets

Three blocking checks apply. Identify the conflict on mute, maintain attachment across every cut and preserve the intended inward elbow. [Fault-injection tests](../../tools/animation/test_motion.py) deliberately reverse the bend and hand and slide a planted foot. [Full gates](../../references/animated-comedy-qa.md) cover the remaining review.

[Production desk](../../references/animated-comedy.md) · [Acceptance checks](../../references/animated-comedy-qa.md) · [Research and test results](../../references/animated-comedy-research.md)

Use this for original animated character performance. Keep people as individually redrawn 2D layers, sets as camera-projectable 3D geometry, and occlusion intentional. The world can have real depth without a rounded 3D head. Keep approved proportions, line weight, hair and silhouette across lenses. Never stretch or morph a completed still to imitate acting.

## Direct the information

Write what the viewer believes immediately before and after each shot. If nothing changes, combine shots. Try the following alternatives against the same premise.

| Problem | Useful composition | Exit cue | Avoid |
|---|---|---|---|
| Unfair split | Price and share in one plane beside Frank's face | His gaze drops to the salad | A four-second walk to the restaurant |
| Mechanical jam | A red wrapper cuts diagonally across a grid of slots | The viewer recognizes the snag | Atmosphere hiding which item failed |
| Low battery | The red percentage above a connector about to fall | Motion crosses the shelf edge | Giving away the occupied outlet |
| Restaurant roll call | Overhead slide from lobster to steak, then a wider drinks count | Match named food, land before the next noun | Tall glasses hiding a plate in a low angle |
| Elegant but wrong fix | Lock the rails as a visual axis, track the carriage once | Docking click, then a dead battery | Orbiting to demonstrate set detail |
| Realization | Insert of the one outlet, unplugged charger, spatial proof, face | Let the eyes finish the thought | Another explanation after the image reads |

Set one action axis. Draw the eyeline, hand entry side, hero position and relative scale in each thumbnail. Use a neutral overhead or an explicit moving bridge before crossing it. Give a reversal a new shot size. Use a locked reaction after a larger move. Vary angles by meaning, not by rotating on every line. Choose the lens with camera position. A digital crop changes emphasis but cannot reveal a hidden plate. Example vertical FOVs in these tests include 36° for the socket, 46° for the tracking move and 61° for the jam. These are vertical angles, not full-frame lens equivalents.

Use one evaluated timeline for camera position, target, focus distance, object state and performance. Interpolate positions with eased or continuous curves, orientations with consistent quaternion signs, and holds with real holds. Check near objects for parallax spikes. For a tracking shot compare the subject's screen position over time. A smooth camera can still lose its subject. An immediate cut on a hand or gaze often beats a dissolve. Keep motion through the cut, or explicitly show elapsed time with a new state and a connecting cue.

## Draw and rig

1. Put hip and collar anchors in torso space. Draw bottom layers past the waistband under all approved bends. Parent sleeves and garment seams to the same shoulder transforms. Test the most extreme lean, then the frames immediately before and after. Keep both the passing hand and the far arm on the correct side of the body.
2. Order each arm by screen side for the front or three-quarter view. Use shoulder **A**, palm **P**, drawing scale **s** and side **k** of −1 or +1. In reflected local coordinates let d = ((Px−Ax)k, Py−Ay)/s and u = d/|d|. Place the elbow at d/2 + h(−uy, ux), undo the reflection and scale, then translate by A. For a downward reach this sends the elbow inward. Pick h from the pose. A relaxed arm in the tested rig uses about 6 drawing units and an active reach can approach 51. Bound h by sqrt(max(0, 96² − |d|²/4)) and reject an unreachable target. Move the shoulder or stage the object closer. Never let clamping hide a dislocation.
3. Put the wrist **back along the elbow-to-palm tangent** from P. The Cut A example uses 17 units on a wrap, 22 on an open hand and 28 on a point, with a 192-unit maximum shoulder-to-palm reach. Connect the small noodle fingers with the arm's continuous ink. Draw the prop between palm and fingers. A point touches at the fingertip. A wrap locks the handle to the grip. Do not rotate a disconnected hand disk. Re-author the bend guide for a reverse angle, foreshortened reach or crossing gesture.
4. Fix the same world contact until visible release. Reach, settle, apply load, move together, open, separate. Keep a handle transform and an attachment owner per frame. Show the object entering the hand, including across a cut. For the menu test the prop slides in during frames 420–441, then follows the palm from 442.
5. Give feet stance intervals and world contacts. Rotate or shift weight around the planted heel or toe. Preserve shoulder and hip counter-motion. A hidden foot receives no visual credit. For dialogue, move the eyes first, then the head and shoulders. Allow a blink to bridge a change of thought. Keep pupil, eye, brow, mouth, glasses and hair bounds separate under turns and speech. Use layered hair clumps with tapered ends and overlap at the hairline. Avoid a single capsule.
6. Render people to transparent sheets from the same camera transform as the set. Match world scale at their depth, clip limbs behind tables with deliberate mattes and redraw fingers in front of grips. Check the actual composited silhouette. A whole plane shifted forward can cut through a table, and a correct 2D drawing can disappear behind the wrong surface.

## Light, surface and space

- Start with a motivated source such as the vending display, bedside lamp or pendant. Separate foreground, playable midground and quieter depth. Put high contrast at the action. Vary textile weave, painted wood grain, tile seams, dust and reflection breakup at a common world scale. Reuse trim and normal detail for scored grooves. Reserve real geometry for silhouettes, load-bearing joints, contact edges and visible parallax.
- Make metal reflect a meaningful bright strip and a darker field. Tune roughness before adding highlights. Bevel contact edges. Use dielectric rubber with broader rough highlights, a tread normal and an intentional contact patch. Fit the tire into the wheel arch and occlude the axle. Keep door seams and suitcase scoring in normals unless their depth changes the silhouette. Validate at close and release scale.
- Ground a prop with contact shade and a matching shadow direction. For a wet floor reflect from a mirrored camera with a clip plane, distort modestly with local normals and fade by viewing angle and roughness. Inspect both feet and reflected bases for gaps and doubles. Keep surface texture quieter behind faces and words.
- A rim starts from the actor's actual alpha. Subtract a translated copy toward the light, tint the exposed edge and composite lightly. Mask the far side. Compare against an identical pose without rim. Avoid an all-around sticker stroke. Source-side highlights can disappear on pale faces, so check against the final background.
- For shafts reconstruct surface depth, sample along the visible ray only and test whether the ray toward the source passes through the window or slat. A prior study used 28 samples plus a narrow dust layer. If the opening moves, move the volume and shadow blockers together. With arbitrary blockers use a shadow test or omit the beam. Reject clipped facial contrast, haze on ink or sparkling samples. A night insert may need no shafts.
- Set focus on the evidence. Lock the depth at a hold, follow it through a ride, and leave the destination label sharp at the dock. Compare with blur disabled. Check for high-contrast fringes around actor planes. Preserve readable plate edges, normal detail and clean masks through the final encode.

## Reuse

Save separate versioned entries for the stage, props, surface maps, shader setup, light rig, camera path, cast and clothing layers, expression set, attachment poses, motion and cue sheet. Keep a source hash, dependencies, license, scale, pivot, intended view, proof and limitations with each. Evaluate the exact story task each time. Reuse proven pieces, adapt mismatches as new versions, and reject a fit when the silhouette, action or rights fail. Record which version each shot consumed. Follow the [work sheet](../../templates/animated-comedy.md).
