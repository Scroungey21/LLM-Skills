# Screenshots and GIFs

## Screenshots

- Real app, real data, native resolution. Crop to the window. No taskbar, no desktop, no other windows bleeding in at rounded corners (trim 8 to 12 px from frameless windows).
- Remove personal paths, usernames, emails, tokens. Either run with a clean folder or crop. Check every shot by eye.
- Use believable content: named profiles, real file lists, a real log. Empty states only when the empty state is the point.
- Same window size and theme across a set. If the app has dark and light, shoot both and use `<picture>`.
- One hero plus 3 or 4 supporting shots. Extras go to `docs/`.
- Name by content: `game-files.png`, not `Screenshot (14).png`. Alt text describes what is shown.
- README width 600 to 900 px (`<img width="800">`). PNG for UI, JPG (quality ~88) for in-game art. Optimise anything over about 300 KB.
- Social preview: 1280x640 PNG under 1 MB, name large, centre-safe, one line of text.

## GIFs

- 5 to 12 s, one task per clip. Start state for about 1 s, the action, the result held 1 to 2 s.
- 10 fps for UI (12 to 15 only for animation that must look smooth), width 640 to 960 px.
- Under 5 MB. Hard limit 10 MB on GitHub. Size levers in order: dimensions, fps, length, colours (`max_colors=96`), then switch to mp4/webm.
- Cursor visible and slow. Cut loading waits. No fake-fast typing.
- Terminal demos: 80 to 100 columns, dark theme, big font, generated from a script (VHS tape or asciinema + agg).
- Always look at a contact sheet of the frames before keeping a clip.

## Windows GUI workflow (scripted, repeatable)

Needs Python with Pillow and ffmpeg on PATH. PowerShell is more reliable than Git Bash on Windows for this (Bash forks can fail).

1. Start the app and note the exact window title.
2. Use `scripts/window_capture.py` as a module:

```python
import sys; sys.path.insert(0, "path/to/skill/scripts")
import window_capture as wc
wc.set_title("My App")          # exact title text of the window
wc.focus()
wc.click(116, 42)               # coordinates relative to the window's top-left
wc.shot("shots/home.png")
wc.frames("frames/tour/", seconds=3, fps=10)   # record 3 s
```

3. Find click coordinates from a first full-window screenshot, not by guessing.
4. Build the GIF:

```powershell
python frames_to_gif.py frames/tour out.gif --crop 10,3,10,12 --width 960 --fps 10
```

It crops the given margins (left, top, right, bottom), scales with lanczos, builds a palette, and prints the file size.
5. Make a contact sheet (every Nth frame in a grid) and read it. Re-record if a click missed or something private shows.

If the app is DPI scaled, the script calls `SetProcessDPIAware` so window coordinates and screen pixels agree.

## Other tools

- ScreenToGif (Windows): record, trim frames, export with gifski or ffmpeg.
- VHS (charmbracelet): `.tape` script to GIF/mp4/webm. Commit the tape.
- asciinema + agg: real terminal session to GIF.
- gifski: best palette per frame. `gifski --fps 10 --width 800 --quality 80 -o out.gif frames/*.png`.
- ffmpeg two-pass: `palettegen` then `paletteuse` with `dither=bayer:bayer_scale=4`, `flags=lanczos` when scaling.
- GitHub drag-and-drop upload in an issue or PR draft returns a `user-attachments` URL, which keeps big files out of git history.

## Mistakes seen in practice

- Keep the frames folder clean. A script that globs `*.png` will also pick up cropped copies or contact sheets left in it and produce a clip twice as long and 15 MB.
- Frames must all be one size. A window that moved or resized mid-recording breaks ffmpeg; `frames_to_gif.py` resizes every frame to the first frame's size.
- A progress bar that takes longer than your clip never finishes on screen. Time the action once, then record that long plus a 1 to 2 s hold.
- Frameless windows leak 5 to 10 px of the desktop at the edges. Crop it.
- Screenshots of a launcher or game show third-party art and local paths. List which shots do, and tell the user before the repo goes public.
