"""正式網站：dist/"""

import datetime as dt
import shutil

from . import link
from .assets import write_assets
from .pages import all_pages
from .settings import DIST, NAME, SITE
from .shell import NO_INDEX, body, document

NOT_FOUND = '<section class="hero"><h1>這頁不在了</h1><p>活動可能換了網址。</p></section>'


def build_site():
    shutil.rmtree(DIST, ignore_errors=True)
    link.preview = False
    pages = {}
    for path, make in all_pages():
        link.current = path
        title, desc, main, ld = make()
        pages[path] = (title, desc, body(path, main), ld)
    link.current = "404.html"
    pages["404.html"] = (f"找不到頁面｜{NAME}", "找不到這個頁面。", body("404.html", NOT_FOUND), [])

    urls = write_assets({p: x[2] for p, x in pages.items()})
    for path, (title, desc, content, ld) in pages.items():
        link.current = path
        file = DIST / (path if path.endswith(".html") else path + "index.html")
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(document(path, title, desc, content, ld, urls), encoding="utf-8")

    index = [p for p in pages if p not in NO_INDEX]
    _for_search_engines(index)
    return len(pages) - 1, len(index)


def _for_search_engines(index):
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date()
    urls = "".join(f"<url><loc>{SITE + p}</loc><lastmod>{today}</lastmod></url>\n" for p in index)
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n',
        encoding="utf-8",
    )
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")
    (DIST / ".nojekyll").write_text("")
