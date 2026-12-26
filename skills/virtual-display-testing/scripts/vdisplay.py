"""vdisplay.py - Keeps game and app test windows off the user's screens (Windows, no packages needed).

WHAT:      runs a command on a virtual monitor (Parsec Virtual Display Driver), or past the edge of every screen,
           and takes pictures of the virtual monitor.
TALKS TO:  the Parsec driver's device (interface as in github.com/nomi-san/parsec-vdd, (c) 2023 Nguyen Duy),
           user32, gdi32, setupapi.
EDIT HERE: OFFSCREEN_GAP, WATCH_IDLE.

  python vdisplay.py status
  python vdisplay.py run -- <command ...>              {x} and {y} in the command become the test screen's corner;
                                                       {dx} and {dy} too, counted from the top left of all monitors
  python vdisplay.py run --offscreen -- <command ...>  no driver: the windows go past the last screen
  python vdisplay.py watch <text> [text ...]           move other programs' test windows there as they open; a
                                                       program counts when its command line has one of the texts
  python vdisplay.py shot <picture.png>                while a "run" or "watch" is going
"""
import contextlib
import ctypes
import ctypes.wintypes as W
import os
import struct
import subprocess
import sys
import threading
import time
import zlib

OFFSCREEN_GAP = 200
WATCH_IDLE = 900  # seconds without a match before "watch" removes its screen and ends
ADAPTER = "Parsec Virtual Display Adapter"
ADD, REMOVE, UPDATE = 0x0022E004, 0x0022A008, 0x0022A00C

user32 = ctypes.WinDLL("user32")
gdi32 = ctypes.WinDLL("gdi32")
kernel32 = ctypes.WinDLL("kernel32")
setupapi = ctypes.WinDLL("setupapi")
ntdll = ctypes.WinDLL("ntdll")
user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))  # positions and sizes in real pixels
kernel32.CreateFileW.restype = W.HANDLE
kernel32.OpenProcess.restype = W.HANDLE
ntdll.NtQueryInformationProcess.argtypes = [W.HANDLE, ctypes.c_int, ctypes.c_void_p, W.ULONG, ctypes.c_void_p]
kernel32.CreateEventW.restype = W.HANDLE
kernel32.CreateToolhelp32Snapshot.restype = W.HANDLE
kernel32.DeviceIoControl.argtypes = [W.HANDLE, W.DWORD, ctypes.c_void_p, W.DWORD, ctypes.c_void_p, W.DWORD,
                                     ctypes.c_void_p, ctypes.c_void_p]
kernel32.GetOverlappedResultEx.argtypes = [W.HANDLE, ctypes.c_void_p, ctypes.c_void_p, W.DWORD, W.BOOL]
kernel32.CloseHandle.argtypes = [W.HANDLE]
kernel32.Process32FirstW.argtypes = kernel32.Process32NextW.argtypes = [W.HANDLE, ctypes.c_void_p]
setupapi.SetupDiGetClassDevsW.restype = W.HANDLE
setupapi.SetupDiEnumDeviceInterfaces.argtypes = [W.HANDLE, ctypes.c_void_p, ctypes.c_void_p, W.DWORD, ctypes.c_void_p]
setupapi.SetupDiGetDeviceInterfaceDetailW.argtypes = [W.HANDLE, ctypes.c_void_p, ctypes.c_void_p, W.DWORD,
                                                      ctypes.c_void_p, ctypes.c_void_p]
setupapi.SetupDiDestroyDeviceInfoList.argtypes = [W.HANDLE]
user32.GetDC.restype = W.HDC
user32.ReleaseDC.argtypes = [W.HWND, W.HDC]
gdi32.CreateCompatibleDC.restype = W.HDC
gdi32.CreateCompatibleDC.argtypes = [W.HDC]
gdi32.CreateDIBSection.restype = W.HBITMAP
gdi32.CreateDIBSection.argtypes = [W.HDC, ctypes.c_void_p, W.UINT, ctypes.c_void_p, W.HANDLE, W.DWORD]
gdi32.SelectObject.argtypes = [W.HDC, W.HANDLE]
gdi32.BitBlt.argtypes = [W.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, W.HDC, ctypes.c_int,
                         ctypes.c_int, W.DWORD]
user32.SetWindowPos.argtypes = [W.HWND, W.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, W.UINT]


class GUID(ctypes.Structure):
    _fields_ = [("a", W.DWORD), ("b", W.WORD), ("c", W.WORD), ("d", ctypes.c_ubyte * 8)]


class INTERFACE(ctypes.Structure):
    _fields_ = [("cbSize", W.DWORD), ("guid", GUID), ("flags", W.DWORD), ("reserved", ctypes.c_void_p)]


class OVERLAPPED(ctypes.Structure):
    _fields_ = [("internal", ctypes.c_void_p), ("internal_high", ctypes.c_void_p), ("offset", W.DWORD),
                ("offset_high", W.DWORD), ("event", W.HANDLE)]


class DEVICE(ctypes.Structure):
    _fields_ = [("cb", W.DWORD), ("name", W.WCHAR * 32), ("adapter", W.WCHAR * 128), ("flags", W.DWORD),
                ("id", W.WCHAR * 128), ("key", W.WCHAR * 128)]


class MODE(ctypes.Structure):  # DEVMODEW, 220 bytes
    _fields_ = [("name", W.WCHAR * 32), ("versions", W.WORD * 2), ("size", W.WORD), ("extra", W.WORD),
                ("fields", W.DWORD), ("x", W.LONG), ("y", W.LONG), ("layout", W.DWORD * 2), ("print", W.SHORT * 5),
                ("form", W.WCHAR * 32), ("dpi", W.WORD), ("bits", W.DWORD), ("width", W.DWORD), ("height", W.DWORD),
                ("rest", W.DWORD * 10)]


class PROCESS(ctypes.Structure):
    _fields_ = [("size", W.DWORD), ("usage", W.DWORD), ("pid", W.DWORD), ("heap", ctypes.c_void_p),
                ("module", W.DWORD), ("threads", W.DWORD), ("parent", W.DWORD), ("priority", W.LONG),
                ("flags", W.DWORD), ("exe", W.WCHAR * 260)]


def screens():
    """(name, adapter, x, y, width, height) of every monitor on the desktop."""
    found, index, device = [], 0, DEVICE()
    device.cb = ctypes.sizeof(device)
    while user32.EnumDisplayDevicesW(None, index, ctypes.byref(device), 0):
        index += 1
        mode = MODE()
        mode.size = ctypes.sizeof(mode)
        if device.flags & 1 and user32.EnumDisplaySettingsW(device.name, -1, ctypes.byref(mode)):
            found.append((device.name, device.adapter, mode.x, mode.y, mode.width, mode.height))
    return found


def open_driver():
    """A handle to the virtual display driver, or None when it is not installed."""
    guid = GUID(0x00B41627, 0x04C4, 0x429E, (ctypes.c_ubyte * 8)(0xA2, 0x6E, 0x02, 0x65, 0xCF, 0x50, 0xC8, 0xFA))
    devices = setupapi.SetupDiGetClassDevsW(ctypes.byref(guid), None, None, 0x12)
    item, handle = INTERFACE(), None
    item.cbSize = ctypes.sizeof(item)
    if setupapi.SetupDiEnumDeviceInterfaces(devices, None, ctypes.byref(guid), 0, ctypes.byref(item)):
        need = W.DWORD()
        setupapi.SetupDiGetDeviceInterfaceDetailW(devices, ctypes.byref(item), None, 0, ctypes.byref(need), None)
        detail = ctypes.create_string_buffer(need.value)
        struct.pack_into("I", detail, 0, 8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 6)
        if setupapi.SetupDiGetDeviceInterfaceDetailW(devices, ctypes.byref(item), detail, need, None, None):
            path = ctypes.wstring_at(ctypes.addressof(detail) + 4)
            handle = kernel32.CreateFileW(path, 0xC0000000, 3, None, 3, 0xE0000080, None)
            if handle == W.HANDLE(-1).value:
                handle = None
    setupapi.SetupDiDestroyDeviceInfoList(devices)
    return handle


def ioctl(driver, code, data=b""):
    sent = ctypes.create_string_buffer(data.ljust(32, b"\0"), 32)
    answer, count, wait = W.DWORD(), W.DWORD(), OVERLAPPED()
    wait.event = kernel32.CreateEventW(None, True, False, None)
    kernel32.DeviceIoControl(driver, code, sent, 32, ctypes.byref(answer), 4, None, ctypes.byref(wait))
    done = kernel32.GetOverlappedResultEx(driver, ctypes.byref(wait), ctypes.byref(count), 5000, False)
    kernel32.CloseHandle(wait.event)
    return answer.value if done else -1


def processes():
    """{process id: id of the process that started it}"""
    snapshot, entry, parents = kernel32.CreateToolhelp32Snapshot(2, 0), PROCESS(), {}
    entry.size = ctypes.sizeof(entry)
    more = kernel32.Process32FirstW(snapshot, ctypes.byref(entry))
    while more:
        parents[entry.pid] = entry.parent
        more = kernel32.Process32NextW(snapshot, ctypes.byref(entry))
    kernel32.CloseHandle(snapshot)
    return parents


def command_line(pid):
    process = kernel32.OpenProcess(0x1000, False, pid)
    if not process:
        return ""
    answer = ctypes.create_string_buffer(65536)
    failed = ntdll.NtQueryInformationProcess(process, 60, answer, len(answer), None)
    kernel32.CloseHandle(process)
    if failed:
        return ""
    # A UNICODE_STRING: the length in bytes, then (at offset 8) the address of the text.
    length, address = struct.unpack_from("H", answer)[0], ctypes.c_void_p.from_buffer(answer, 8).value
    return ctypes.wstring_at(address, length // 2)


def family(root):
    """The process and everything it started."""
    parents, found = processes(), {root}
    for _ in range(8):
        found |= {pid for pid, parent in parents.items() if parent in found}
    return found


def move_windows(pids, x, y):
    def visit(window, _):
        owner, rect = W.DWORD(), W.RECT()
        user32.GetWindowThreadProcessId(window, ctypes.byref(owner))
        if owner.value in pids and user32.IsWindowVisible(window):
            user32.GetWindowRect(window, ctypes.byref(rect))
            if rect.left < x or rect.top < y:
                user32.SetWindowPos(window, None, x, y, 0, 0, 0x4015)  # same size and order, no focus, no waiting
        return True

    user32.EnumWindows(ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)(visit), 0)


@contextlib.contextmanager
def virtual_screen():
    """A virtual monitor for as long as the block lasts. Gives its screens() row, or None when there is none."""
    driver = open_driver()
    if driver is None:
        print("vdisplay: no Parsec Virtual Display Driver", file=sys.stderr)
        yield None
        return
    before, stop = {s[0] for s in screens()}, threading.Event()
    index = ioctl(driver, ADD)

    def keep_alive():  # the driver removes its screens about a second after the last ping
        while not stop.is_set():
            ioctl(driver, UPDATE)
            time.sleep(0.05)

    threading.Thread(target=keep_alive, daemon=True).start()
    try:
        screen = None
        for _ in range(100):
            screen = next((s for s in screens() if s[1] == ADAPTER and s[0] not in before), None)
            if screen:
                print(f"vdisplay: test screen {screen[4]}x{screen[5]} at {screen[2]},{screen[3]}", file=sys.stderr,
                      flush=True)
                break
            time.sleep(0.1)
        else:
            print("vdisplay: no new screen appeared (Win+P must say Extend)", file=sys.stderr)
        yield screen
    finally:
        stop.set()
        ioctl(driver, REMOVE, struct.pack(">H", index))
        ioctl(driver, UPDATE)
        kernel32.CloseHandle(driver)


def watch(matches):
    """Keeps a virtual screen on and moves to it the windows of every process whose command line has a match."""
    with virtual_screen() as screen:
        if screen is None:
            return 1
        seen, moved = time.time(), set()
        while time.time() - seen < WATCH_IDLE:
            pids = {pid for pid in processes() if any(match in command_line(pid) for match in matches)}
            pids.discard(os.getpid())
            if pids:
                seen = time.time()
                for pid in pids - moved:
                    print(f"vdisplay: watching process {pid}", flush=True)
                moved |= pids
                move_windows(pids, screen[2], screen[3])
            time.sleep(0.1)
    return 0


def run(command, offscreen):
    with contextlib.nullcontext() if offscreen else virtual_screen() as screen:
        if screen:
            x, y = screen[2], screen[3]
        else:
            x, y = max(s[2] + s[4] for s in screens()) + OFFSCREEN_GAP, 0
        # A window cannot always be moved while its program loads, so the command says where to open it. Some
        # programs count from the top left corner of all the monitors together: they take {dx} and {dy}.
        left, top = min(s[2] for s in screens()), min(s[3] for s in screens())
        for key, value in (("{x}", x), ("{y}", y), ("{dx}", x - left), ("{dy}", y - top)):
            command = [part.replace(key, str(value)) for part in command]
        child = subprocess.Popen(command)
        while child.poll() is None:
            move_windows(family(child.pid), x, y)
            time.sleep(0.1)
        return child.returncode


def shot(path):
    """A PNG of the virtual screen."""
    screen = next((s for s in screens() if s[1] == ADAPTER), None)
    if screen is None:
        sys.exit("vdisplay: there is no virtual screen now; take the picture while 'run' or 'watch' is going")
    _, _, x, y, width, height = screen
    desktop = user32.GetDC(None)
    memory = gdi32.CreateCompatibleDC(desktop)
    header = ctypes.create_string_buffer(struct.pack("IiiHHIIiiII", 40, width, -height, 1, 32, 0, 0, 0, 0, 0, 0))
    pixels = ctypes.c_void_p()
    bitmap = gdi32.CreateDIBSection(desktop, header, 0, ctypes.byref(pixels), None, 0)
    gdi32.SelectObject(memory, bitmap)
    gdi32.BitBlt(memory, 0, 0, width, height, desktop, x, y, 0x40CC0020)
    bgra = ctypes.string_at(pixels, width * height * 4)
    user32.ReleaseDC(None, desktop)
    rgb = bytearray(width * height * 3)
    rgb[0::3], rgb[1::3], rgb[2::3] = bgra[2::4], bgra[1::4], bgra[0::4]
    rows = b"".join(b"\0" + rgb[line * width * 3:(line + 1) * width * 3] for line in range(height))

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    with open(path, "wb") as file:
        file.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
                   + chunk(b"IDAT", zlib.compress(rows, 6)) + chunk(b"IEND", b""))
    print(path)


if __name__ == "__main__":
    job, rest = (sys.argv[1:2] or ["status"])[0], sys.argv[2:]
    if job == "status":
        driver = open_driver()
        print("driver:", "ready" if driver else "not installed")
        for name, adapter, x, y, width, height in screens():
            print(f"{name}  {width}x{height} at {x},{y}  {adapter}")
    elif job == "run" and "--" in rest:
        sys.exit(run(rest[rest.index("--") + 1:], "--offscreen" in rest[:rest.index("--")]))
    elif job == "watch" and rest:
        sys.exit(watch(rest))
    elif job == "shot" and rest:
        shot(rest[0])
    else:
        sys.exit(__doc__)
