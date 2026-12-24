"""測試用：在本機開一個跟 GitHub Pages 一樣的網站，還有一個打開瀏覽器的小工具"""

import http.server
import threading
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import sync_playwright

DIST = Path(__file__).resolve().parent.parent / "dist"
PORT = 8300
BASE = f"http://127.0.0.1:{PORT}/chillnali/"


class _Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        return str(DIST / super().translate_path(path.removeprefix("/chillnali"))[len(str(Path.cwd())) + 1 :])

    def log_message(self, *a):
        pass


@contextmanager
def browser():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), _Handler)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()
    s.shutdown()


class Report:
    def __init__(self):
        self.bad = []
        self.good = 0

    def check(self, ok, text):
        if ok:
            self.good += 1
        else:
            self.bad.append(text)
            print("  ✕", text)

    def done(self, name):
        print(f"{name}：{self.good} 項通過，{len(self.bad)} 項有問題")
        return not self.bad
