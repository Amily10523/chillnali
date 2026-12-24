"""單檔預覽：preview/index.html。所有頁面放在同一個檔案，用 # 切換"""

from html import escape as h

from . import link
from .assets import bundle_css, bundle_js, data_js
from .frame import drawer, footer, header
from .pages import all_pages
from .settings import NAME, ROOT

FONT = (
    '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" '
    'href="https://fonts.googleapis.com/css2?family=Chiron+GoRound+TC:wght@300..900&family=Fredoka:wght@500&display=swap">'
)
ABOUT = (
    "台北角色 IP 展覽、快閃店與聯名咖啡廳的網站預覽。可以搜尋和篩選活動、看活動頁，加入清單後選一天，"
    "查看哪些能去、哪些要先預約。白底、藍色細線和藍白票根，活動排成一張張票根，有一隻圖釘會跟著跳。"
)


def build_preview():
    link.preview = True
    pages = [(p.strip("/").replace("/", "-") or "home", make()) for p, make in all_pages()]
    templates = "".join(f'<template id="p-{k}" data-t="{h(x[0])}">{x[2]}</template>' for k, x in pages)
    router = (ROOT / "src/preview-router.js").read_text(encoding="utf-8")
    out = ROOT / "preview/index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(
        '<!DOCTYPE html><html lang="zh-Hant-TW"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{NAME}</title>'
        f'<meta name="claude:search" content="{ABOUT}">{FONT}<style>{bundle_css()}</style></head><body>'
        f'{header()}{drawer()}<main><div class="wrap" id="view">{pages[0][1][2]}</div></main>{footer()}{templates}'
        f"<script>window.PREVIEW=true;{data_js()}</script><script>{bundle_js()}</script><script>{router}</script></body></html>",
        encoding="utf-8",
    )
    link.preview = False
