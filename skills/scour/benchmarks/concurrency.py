# FILE: concurrency.py
# WHAT: Measures how much fetching several pages at once saves, on a local server with a fixed delay.
# ROLE: benchmarks
# TALKS TO: ../scripts/connections/web.py
# EDIT HERE: PAGES, DELAY_SECONDS.

# ===== 1. SETUP: imports, settings, connections, tools =====
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

os.environ.update({"SCOUR_ALLOW_LOCAL": "1", "SCOUR_HOST_PAUSE": "0", "NO_PROXY": "127.0.0.1",
                   "no_proxy": "127.0.0.1"})
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "scripts" / name) for name in ("rules", "connections")]
import web  # noqa: E402

PAGES, DELAY_SECONDS = 32, 0.25

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

class Slow(BaseHTTPRequestHandler):
    def do_GET(self):
        time.sleep(DELAY_SECONDS)
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(b"<p>page text</p>")

    def log_message(self, *arguments):
        pass


def timed(workers, urls):
    started = time.time()
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(web.read_page, urls))
    return round(time.time() - started, 2)

# ===== 3. RUN: what executes when this file is used =====
if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 0), Slow)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    addresses = [f"http://127.0.0.1:{server.server_port}/{number}" for number in range(PAGES)]
    results = {"pages": PAGES, "delay seconds": DELAY_SECONDS, "one at a time": timed(1, addresses),
               "eight at once": timed(8, addresses), "note": "one host, pause between requests switched off"}
    server.shutdown()
    Path(__file__).with_name("results").joinpath("concurrency.json").write_text(json.dumps(results, indent=1))
    print(results)
