"""Drive and capture a Windows GUI window: focus, click, screenshot, record frames.

Usage as a module:
    import window_capture as wc
    wc.set_title("My App")       # exact window title
    wc.focus(); wc.click(116, 42); wc.shot("home.png"); wc.frames("frames/a/", 3, fps=10)

Coordinates are relative to the window's top-left corner. Needs Pillow. Windows only.
"""
import ctypes
import os
import time
from ctypes import wintypes

from PIL import ImageGrab

ctypes.windll.user32.SetProcessDPIAware()
_u = ctypes.windll.user32
_title = None


def set_title(title):
    global _title
    _title = title


def hwnd():
    found = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def each(h, _):
        n = _u.GetWindowTextLengthW(h)
        buf = ctypes.create_unicode_buffer(n + 1)
        _u.GetWindowTextW(h, buf, n + 1)
        if buf.value == _title and _u.IsWindowVisible(h):
            found.append(h)
        return True

    _u.EnumWindows(each, 0)
    if not found:
        raise RuntimeError(f"No visible window titled {_title!r}")
    return found[0]


def rect():
    r = wintypes.RECT()
    _u.GetWindowRect(hwnd(), ctypes.byref(r))
    return r.left, r.top, r.right, r.bottom


def focus():
    _u.SetForegroundWindow(hwnd())
    time.sleep(0.3)


def move(x, y):
    left, top, _, _ = rect()
    _u.SetCursorPos(left + x, top + y)


def click(x, y):
    move(x, y)
    time.sleep(0.08)
    _u.mouse_event(2, 0, 0, 0, 0)  # left down
    time.sleep(0.05)
    _u.mouse_event(4, 0, 0, 0, 0)  # left up


def shot(path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    ImageGrab.grab(bbox=rect(), all_screens=True).save(path)


def frames(folder, seconds, fps=10, start=0):
    """Save numbered PNGs (0000.png ...) for `seconds`. Returns the next frame number."""
    os.makedirs(folder, exist_ok=True)
    n = start
    for _ in range(int(seconds * fps)):
        t = time.time()
        shot(os.path.join(folder, f"{n:04d}.png"))
        n += 1
        time.sleep(max(0, 1 / fps - (time.time() - t)))
    return n
