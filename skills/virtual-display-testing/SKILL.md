---
name: virtual-display-testing
description: Test games and apps without opening windows on the user's screens - headless first, then a virtual display (Windows with the Parsec driver, Linux with Xvfb), then off screen. Use it whenever you are about to launch a game, app, engine, emulator or browser to test, screenshot or record it, whenever a test would open a window, and whenever the user says to clear their screen, test in the background, or use a virtual display or second screen for testing.
---

# Virtual display testing

The user's monitors are for the user. A test does not open a window on them, unless the user asks to watch it.

## Screens change only at a time the user gives

Adding or removing a virtual screen disturbs every monitor, and that interrupts a game or a video.

- While the user may be playing, test headless only. A window that opens off screen can also take the focus from them.
- Before any run that needs a screen, ask the user for a time. If they just asked for the virtual screen, that is the time.
- Do all the windowed tests in one `run`, so that the screen is added once and removed once. For several tests, `run` one
  script that starts them all.
- Use `watch` only in that time: it removes its screen by itself after 15 minutes without a test, which is one more change.
- If the user says their screens keep changing, stop your `run` or `watch`, tell them that this changes the screens one
  last time, and start no other.

## Pick the first way that works

| Way | What happens | Use it for |
|---|---|---|
| 1. Headless | No window at all | Logic, unit tests, builds, servers |
| 2. Virtual display | The program draws on a monitor that exists only for the test | Rendering, screenshots, input, frame rate |
| 3. Off screen | The window goes past the edge of the last monitor | Only when there is no virtual display driver |

Keep tests silent too (Godot: `--audio-driver Dummy`, Chrome: `--mute-audio`), and give them a throwaway user folder so
that they cannot touch real saves or settings.

## Headless

- **Godot:** `--headless`. It draws nothing, so it gives no screenshots.
- **Unity:** `-batchmode -quit`, plus `-nographics` when nothing must render.
- **Unreal:** `-nullrhi -unattended -nosplash`.
- **Web:** Playwright or Puppeteer in headless mode, or Chrome with `--headless=new`.
- **Android emulator:** `-no-window`.

## Windows: `scripts/vdisplay.py`

Python 3, no packages. It uses the Parsec Virtual Display Driver (it comes with Parsec, or from the releases of
[nomi-san/parsec-vdd](https://github.com/nomi-san/parsec-vdd)). Using an installed driver needs no administrator rights.
Installing one does: ask the user first, and name the file, its source and its size.

```
python scripts/vdisplay.py status                       the monitors, and whether the driver is there
python scripts/vdisplay.py run -- <command ...>         one test: add a screen, run, remove the screen
python scripts/vdisplay.py shot picture.png             a picture of the virtual screen, while run or watch is going
python scripts/vdisplay.py watch <text> [text ...]      in the background: moves other programs' test windows
python scripts/vdisplay.py run --offscreen -- <command ...>
```

- **Tell the program where to open** with `{x}` and `{y}` wherever it takes a position (Chrome:
  `--window-position={x},{y}`). Without that, the window is moved as soon as the program answers, so a slow starter
  shows on a real monitor for a moment.
- **`{dx}` and `{dy}`** are the same corner counted from the top left of all the monitors together. Some programs count
  that way: if a window lands shifted by the width of a monitor that is left of the main one, use these.
- **`watch`** is for test windows that you did not start. A program counts when its command line has one of the texts,
  such as the name of a tests folder. It ends after 15 minutes without one.
- While a virtual screen is on, the mouse can move onto it, and Windows may remember window places there. Keep it on
  only while you test.
- If no new screen appears, Windows is set to "PC screen only" or "Duplicate". Use `--offscreen` and do not change the
  user's display settings.

## Linux

`xvfb-run -a -s "-screen 0 1920x1080x24" <command>` gives the program a display in memory. Installing Xvfb needs the
user's yes.

## macOS

There is no built-in virtual display. Use headless, or ask the user.

## Before you say it is done

1. A screenshot from the virtual screen shows the window, and the window drew something.
2. `status` lists no virtual screen, unless `watch` is meant to keep running.

## Tested

The script: Windows 11 with Parsec VDD 0.45. The engine, browser, emulator and Linux flags come from their
documentation, so check them on your version. The driver's control codes come from nomi-san/parsec-vdd (copyright (c)
2023 Nguyen Duy).
