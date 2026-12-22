# Camera and motion (cross-style)

For 2.5D comedy use [shot selection and blocking](../styles/2-5d-comedy/STYLE.md) and [measured camera checks](../tools/animation/README.md).

Use this for every style. The camera carries most of the direction in the target format, so
its rules are shared and no style may redefine them. A style may only add to them.

## Vocabulary (use these names in shot_list.json)
- pan-to-detail: swing to one part of the scene, then hold.
- push-in: slow dolly toward the subject. Default 4 to 6 seconds for a hero object.
- pull-back-reveal: start close on a detail, widen to show what it belongs to.
- board-zoom: move from one pinned or framed item into the next scene, which lives inside it.
- push-through: the frame passes through a screen, paper, door or window into a new space.
  This is the transition used when a TV or phone screen fills the frame.
- orbit: arc around the subject, 40 degrees at most unless the style says otherwise.
- hold: no move. Use it for readability; every label needs at least one second on screen.
- impact: a sudden event (a gunshot, a strike). Flash on the first frame, recoil, a 0.2 s
  shake, then ease back over 0.4 s.
- slow-measured-sway: intensity, not action. 1 degree per second or less.
- whip-pan: under 0.3 s, always covered by a hidden cut.

## Rules
1. Motion never stops. Some element on screen moves every second, even when the narration
   pauses (the living-environment principle from the Ricks motion study: dust, light,
   parallax, a flicker). A frozen frame is a deliberate beat, not a default.
2. Composition change: at least one change of framing every 2.2 seconds on average. This is
   a starting target taken from the Ricks motion study, not a verified figure for any other
   channel. Report the maximum interval as well as the average.
3. Hidden cuts hide the seam with a move in the frame (a push-through, a whip-pan), never with
   a plain dissolve unless the style says so.
4. A label must stay square to the camera, never cross the subject, and remain readable for
   at least one second.
5. Ease every move in and out (monotone cubic curves, or PCHIP for multi-waypoint paths). No
   linear moves.
6. Waypoints carry names. A move between two subjects is named transit-<from>-<to> so the QA
   can check it. The HES 3D line's camera path (monotone PCHIP, waypoint labels, highlight
   ramp 0.12 s before the spoken word) is the reference implementation.
7. Light the scene before the camera moves in. A move that reveals a dark area fails QA.

## Source material
- sources/ricksclipkit-extract/07_RICKS_DEEP_STUDY.md (motion layers, living environment)
- sources/finn-x/05-camera-grammar-F03.md (camera grammar, adapted here)
- sources/finn-x/03-technique-handbook-G10.md (lenses, motion blur, depth of field)
- sources/ricksclipkit-extract/study/qa_motion.py (motion gate; run it on your own renders)

## Gates
- CAM-1 composition change average and maximum (see rule 2).
- CAM-2 transit names present for every move between subjects.
- CAM-3 every label readable for at least one second.
- CAM-4 no move reveals an unlit area.
