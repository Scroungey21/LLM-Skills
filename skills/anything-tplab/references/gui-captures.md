# Real annotated screenshots for GUI tools (PAGE-8)

A GUI step's picture is a real capture of the pinned tool in the state the step reaches, cropped to one decision and marked in the PAGE-5 colours. This recipe produced the nine pictures of look A, the page the learner picked.

**Status.** The capture half ran once, for the TP01 style sample: Blender 5.3.0 on Windows 11, 9 states, a 1920 × 1009 capture. This file generalises it from that run's two author tools, the capture script and the annotate script; the generalised Blender skeleton below has not been run as written. `scripts/annotate.py` was run on that sample's raw captures, and its output matched the sample's pictures (mean pixel difference below 0.2 of 255).

## The recipe

1. **A throwaway profile.** Point the tool at a fresh settings folder for the capture run, with first-run screens off. Never run a capture on the learner's or the author's real profile: the run opens files and changes settings, and the tool remembers both. The side effect to avoid: run on the real preferences, Blender adds the capture file to the user's recent-files list.
2. **A windowed run, driven by a timer.** Start the real GUI, not a headless run, since headless runs cannot draw the interface. A timer callback walks a list of states as a small state machine:
   - **set** the state with the operators the menus call;
   - **wait** for the redraw (about 1 s);
   - **shoot** a full-window capture to an absolute path, and log the window's area rectangles for cropping;
   - **close** any popup (ESC), then go to the next state.

   It quits the tool after the last state.
3. **Simulated input, where popups need it.** Menus and pies open at the mouse, so the script moves a simulated mouse there first, and sends ESC after each popup shot.
4. **Absolute output paths.** A relative path resolves against the tool's working folder or the open file's folder, not the script's.
5. **Check the true capture size.** Open one PNG and compare its pixel size with the window size the tool reports: display scaling (125 %, 150 %) changes it. Measure crop boxes and marks on the PNG itself. Blender's area rectangles count y from the bottom: on the image, top = height − (y + h).
6. **Crop and annotate.** Write one entry per picture in a JSON spec (raw capture, crop box, marks, output width), then run `python scripts/annotate.py spec.json shots_raw/ img/`.
   - **Orange** (`"kind": "you"`) boxes what the learner clicks or types.
   - **Cyan** (`"kind": "tool"`) boxes what the tool changes.
   - Badges carry the step order, or "!" for a value to look at. A badge sits on the box's corner and is kept inside the crop; when the corner would cover a label (a field's title above the box), set `"badge_at": "left"` or `"right"` to put it beside the box.
   - Crop tight to one decision (FIG-2). Use about 960 px wide for a full-width picture and 450–740 px for side-by-side pairs.
7. **Say what the pictures are.** The states were set by a script, so the page's footer says so in one line (PAGE-4). The person's click-through (CORR-10) checks each picture against what they see, and recaptures the ones that differ.

## Blender

- **Profile.** Set `BLENDER_USER_RESOURCES`, `BLENDER_USER_CONFIG`, `BLENDER_USER_SCRIPTS` and `BLENDER_USER_EXTENSIONS` to folders inside one throwaway directory (the set the style sample's run used; `blender --help` lists them, and `BLENDER_USER_RESOURCES` alone already moves every user folder). In those preferences, turn the splash screen off (`preferences.view.show_splash = False`, saved once into that folder). Do not pass `--factory-startup` to the capture run, because the throwaway preferences are what it should load.
- **Temporary folder.** Blender writes its quit-recovery file (`quit.blend`) to the system temp folder, outside the throwaway profile. Set `preferences.filepaths.temporary_directory` to a folder inside the throwaway directory in the prepared preferences, so a capture run leaves nothing in the real temp folder.
- **Run.** `blender --enable-event-simulate <start.blend> --python capture.py -- <absolute out dir>`. `window.event_simulate` (mouse moves, ESC) is a testing feature that only this flag enables (`blender --help`). `preferences.view.show_splash` was checked to exist in Blender 5.3.
- **Skeleton,** reduced from the style sample's capture script:

```python
import bpy, os, sys
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])     # absolute, always

def view3d():
    win = bpy.context.window_manager.windows[0]
    area = next(a for a in win.screen.areas if a.type == "VIEW_3D")
    return win, area, next(r for r in area.regions if r.type == "WINDOW")

def esc():
    win = view3d()[0]
    for _ in range(2):
        win.event_simulate(type="ESC", value="PRESS")
        win.event_simulate(type="ESC", value="RELEASE")

def shot(name):
    win, area, _ = view3d()
    with bpy.context.temp_override(window=win, area=area):
        bpy.ops.screen.screenshot(filepath=os.path.join(OUT, name + ".png"))
    with open(os.path.join(OUT, "area_rects.txt"), "a", encoding="utf-8") as f:
        for a in win.screen.areas:
            f.write(f"{name} area {a.type} x={a.x} y={a.y} w={a.width} h={a.height}\n")
        f.write(f"{name} window w={win.width} h={win.height}\n")

STEPS = [("01_default", None)]          # add (name, function that sets the state), in step order
state = {"i": 0, "phase": "set"}

def tick():
    if state["i"] >= len(STEPS):
        bpy.ops.wm.quit_blender()
        return None
    name, set_state = STEPS[state["i"]]
    if state["phase"] == "set":
        if set_state:
            set_state()                 # the operators the menus call, under temp_override
        state["phase"] = "shoot"
        return 1.2                      # let the window redraw
    shot(name)
    esc()                               # close a menu or pie left open by this state
    state.update(i=state["i"] + 1, phase="set")
    return 0.8

bpy.app.timers.register(tick, first_interval=2.0)
```

- **Popups.** Before `bpy.ops.wm.call_menu(name=...)` or `call_menu_pie`, move the simulated mouse where the menu should open: `win.event_simulate(type="MOUSEMOVE", value="NOTHING", x=..., y=...)`.
- **Readable captures.** Raise `preferences.view.ui_scale` a little (the sample used 1.15) and open the sidebar (`space.show_region_ui = True`) before the first state.

## Other GUI tools

Use the same pattern through the tool's own scripting hook: a script that sets each state through the tool's API, waits for a redraw and saves a capture. A browser-based tool can use a browser automation library; an editor can use its plugin or script runner. Where the tool has no such hook, the person who clicks the TP through takes the captures (CORR-10), and the annotate pass is the same. This section has not been run on any tool other than Blender.
