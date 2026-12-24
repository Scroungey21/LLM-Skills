#!/usr/bin/env python3
"""sound_lab.py - Opens the sound lab: the mix board with the game beside it, served to this computer only.

WHAT:      a browser does not run a web build from a plain file, so this serves the board and the build on 127.0.0.1
           and opens the page. Nothing else in the folder is served. Close the window to stop it.
TALKS TO:  the page make_mix_board.py wrote, and the web build of the game.
EDIT HERE: nothing; see the options.

usage: sound_lab.py sound_mix_board.html [--game build/soundlab] [--port 8777] [--no-browser]
       --game is the build's folder, relative to the page's folder.
"""
import argparse
import functools
import http.server
import posixpath
import webbrowser
from pathlib import Path
from urllib.parse import quote, unquote


class OnlyTheLab(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".wasm": "application/wasm",
                      ".pck": "application/octet-stream", ".js": "text/javascript", ".data": "application/octet-stream"}

    def __init__(self, *args, page, game, **kwargs):
        self.page, self.game = page, game
        super().__init__(*args, **kwargs)

    def send_head(self):
        path = posixpath.normpath(unquote(self.path.split("?")[0].split("#")[0]))
        if path != self.page and not path.startswith(self.game):
            self.send_error(404)
            return None
        return super().send_head()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")       # a rebuilt board or game is read again
        super().end_headers()

    def log_message(self, *args):
        pass


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page", type=Path)
    ap.add_argument("--game", default="build/soundlab")
    ap.add_argument("--port", type=int, default=8777)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()

    page = a.page.resolve()
    if not page.exists():
        raise SystemExit(f"PROBLEM: no page {page}; build it with make_mix_board.py")
    address = f"http://127.0.0.1:{a.port}/{quote(page.name)}"
    handler = functools.partial(OnlyTheLab, directory=str(page.parent), page=f"/{page.name}",
                                game=f"/{a.game.strip('/')}/")
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", a.port), handler)
    except OSError:
        raise SystemExit(f"Port {a.port} is busy. If the sound lab is already open, use {address}")
    print(f"Sound lab: {address}\nClose this window to stop it.")
    if not a.no_browser:
        webbrowser.open(address)
    server.serve_forever()


if __name__ == "__main__":
    main()
