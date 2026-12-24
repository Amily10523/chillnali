"""樣式、互動、資料、字型：合併、縮小，放進 dist/assets/"""

import hashlib
import json
import re
import shutil
import subprocess

from data import EVENTS, IPS, TYPES

from .facts import venue
from .fonts import make_fonts
from .settings import DIST, ROOT

ESBUILD = ROOT / "node_modules/.bin/esbuild"
FIELDS = "slug word name type venue spot start end hours rule price entry bonus closed note age ip".split()


def bundle(source, *options):
    """把 src/ 裡的小檔案合成一個並縮小"""
    if not ESBUILD.exists():
        raise SystemExit("第一次使用請先執行：npm install")
    cmd = [ESBUILD, ROOT / source, "--bundle", "--minify", "--log-level=warning", *options]
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout


def bundle_css():
    return bundle("src/css/main.css", "--target=chrome120,safari17,firefox121")


def bundle_js():
    return bundle("src/js/main.js", "--format=iife", "--target=es2021", "--charset=utf8")


def data_js():
    """給互動用的活動資料"""
    rows = []
    for e in EVENTS:
        v = venue(e)
        extra = {"vname": v[0], "vshort": v[1], "district": v[2], "ipname": IPS[e["ip"]]}
        rows.append(
            {k: e[k] for k in FIELDS} | extra | {"tname": TYPES[e["type"]][0], "checked": e["checked"]}
        )
    text = json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return f"window.EV={text};"


def write_assets(pages):
    """回傳 {檔名: 帶版本的路徑}。內容一改版本就變，使用者不會拿到舊檔"""
    out = DIST / "assets"
    out.mkdir(parents=True)
    css, js, data = bundle_css(), bundle_js(), data_js()
    text = {k: re.sub(r"<script.*?</script>", "", v, flags=re.S) for k, v in pages.items()}
    files, faces = make_fonts(text[""] + js, "".join(text.values()) + css + js + data)
    for f in files:
        shutil.copy(f, out / f.name)
    urls = {"font": f"assets/{files[0].name}"}
    for name, body in {"site.css": faces + css, "site.js": js, "data.js": data}.items():
        (out / name).write_text(body, encoding="utf-8")
        urls[name] = f"assets/{name}?v={hashlib.sha256(body.encode()).hexdigest()[:8]}"
    for f in (ROOT / "src/static").iterdir():
        shutil.copy(f, out / f.name)
    return urls
