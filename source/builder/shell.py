"""一頁完整的 HTML：<head> 裡的標題、摘要、標準網址、結構化資料，加上頁首頁尾"""

import json
from html import escape as h

from .frame import drawer, footer, header
from .link import link
from .settings import GA4, GSC, NAME, SITE

# 換頁動畫要放在最前面，瀏覽器才來得及用
TRANSITION = "<style>@media(prefers-reduced-motion:no-preference){@view-transition{navigation:auto}}</style>"
NO_INDEX = ("check/", "404.html")


def _meta(path, title, desc):
    out = f'<title>{h(title)}</title><meta name="description" content="{h(desc)}">'
    if path in NO_INDEX:
        out += '<meta name="robots" content="noindex">'
    else:
        out += f'<link rel="canonical" href="{SITE + path}"><meta property="og:url" content="{SITE + path}">'
    if path == "404.html":
        out += f'<base href="{SITE}">'
    out += f'<meta name="google-site-verification" content="{GSC}">'
    og = {
        "og:title": title,
        "og:description": desc,
        "og:site_name": NAME,
        "og:locale": "zh_TW",
        "og:type": "website",
        "og:image": SITE + "assets/share.png",
    }
    out += "".join(f'<meta property="{k}" content="{h(v)}">' for k, v in og.items())
    return out + '<meta name="twitter:card" content="summary_large_image">'


def _tracking():
    if not GA4:
        return ""
    return (
        f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4}"></script>'
        "<script>window.dataLayer=[];function gtag(){dataLayer.push(arguments)}"
        f'gtag("js",new Date());gtag("config","{GA4}")</script>'
    )


def _json(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def body(path, main):
    cls = ' class="ev"' if path.startswith("events/") else ' class="ck"' if path == "check/" else ""
    side = "" if cls else drawer()  # 活動頁和「這天想去哪」不需要篩選
    return f'<body{cls}>{header()}{side}<main><div class="wrap">{main}</div></main>{footer()}</body>'


def document(path, title, desc, content, ld, urls):
    """content 是 body() 的結果；urls 是 write_assets() 給的檔案路徑"""
    return (
        '<!DOCTYPE html>\n<html lang="zh-Hant-TW"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">{TRANSITION}{_meta(path, title, desc)}'
        f'<link rel="icon" href="{link("assets/icon.svg")}" type="image/svg+xml">'
        f'<link rel="preload" href="{link(urls["font"])}" as="font" type="font/woff2" crossorigin>'
        f'<link rel="stylesheet" href="{link(urls["site.css"])}">'
        f'<script defer src="{link(urls["data.js"])}"></script><script defer src="{link(urls["site.js"])}"></script>'
        + "".join(f'<script type="application/ld+json">{_json(x)}</script>' for x in ld)
        + f"{_tracking()}</head>{content}</html>\n"
    )
