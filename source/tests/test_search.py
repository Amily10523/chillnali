"""搜尋架構：不執行 JavaScript，只讀 HTML 原始碼，跟搜尋引擎看到的一樣"""

import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, deque
from html import unescape
from html.parser import HTMLParser
from urllib.parse import urljoin

from server import DIST, Report

sys.path.insert(0, str(DIST.parent))
from data import EVENTS
from data.intros import INTROS

SITE = "https://amily10523.github.io/chillnali/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links, self.h1, self.ld, self.meta = [], [], [], {}
        self.title = self.text = self.canonical = ""
        self.images_without_alt = 0
        self._in = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in ("meta", "link", "input", "br", "img", "base", "path", "rect", "circle"):
            self._in.append((tag, a))
        if tag == "a" and "href" in a:
            self.links.append(a["href"])
        if tag == "meta" and ("name" in a or "property" in a):
            self.meta[a.get("name") or a["property"]] = a["content"]
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a["href"]
        if tag == "h1":
            self.h1.append("")
        if tag == "img" and "alt" not in a:
            self.images_without_alt += 1

    def handle_endtag(self, tag):
        while self._in and self._in.pop()[0] != tag:
            pass

    def handle_data(self, data):
        tags = [t for t, _ in self._in]
        if "script" in tags:
            if self._in[-1][1].get("type") == "application/ld+json":
                self.ld.append(json.loads(data))
            return
        if "style" in tags:
            return
        if "title" in tags:
            self.title += data
        elif "h1" in tags:
            self.h1[-1] += data
        self.text += data


def main():
    r = Report()
    files = {str(f.relative_to(DIST))[: -len("index.html")]: f for f in DIST.rglob("index.html")}
    pages = {k: Page(f) for k, f in files.items()}
    index = {k: p for k, p in pages.items() if "noindex" not in p.meta.get("robots", "")}

    for name in ("title", "canonical"):
        dup = [v for v, n in Counter(getattr(p, name) for p in index.values()).items() if n > 1]
        r.check(not dup, f"{name} 重複 {dup}")
    dup = [v for v, n in Counter(p.meta["description"] for p in index.values()).items() if n > 1]
    r.check(not dup, f"摘要重複 {dup}")

    for k, p in index.items():
        r.check(len(p.h1) == 1 and p.h1[0].strip(), f"{k} 大標 {p.h1}")
        r.check(p.canonical == SITE + k, f"{k} 標準網址 {p.canonical}")
        r.check(15 <= len(p.meta["description"]) <= 160, f"{k} 摘要長度 {len(p.meta['description'])}")
        r.check(len(p.title) <= 60, f"{k} 標題長度 {len(p.title)}")
        kinds = {x["@type"] for x in p.ld}
        need = {"WebSite", "ItemList"} if k == "" else {"BreadcrumbList"}
        need |= {"Event", "FAQPage"} if k.startswith("events/") else set()
        r.check(need <= kinds, f"{k} 缺結構化資料 {need - kinds}")
        r.check(k == "" or 'aria-label="麵包屑"' in files[k].read_text(), f"{k} 沒有麵包屑")
        # 結構化資料寫的內容，頁面上也要看得到
        flat = re.sub(r"\s", "", p.text)
        for x in p.ld:
            if x["@type"] == "FAQPage":
                for q in x["mainEntity"]:
                    r.check(re.sub(r"\s", "", q["name"]) in flat, f"{k} 頁面沒有這題 {q['name']}")
            if x["@type"] == "Event":
                r.check(x["name"] in p.h1[0] and x["startDate"] and x["location"]["address"], f"{k} 活動資料")
                r.check(x.get("endDate", "9999") >= x["startDate"], f"{k} 日期順序")
        r.check(p.images_without_alt == 0, f"{k} 圖片沒有說明文字")

    # 站內連結：不能壞、不能有孤兒頁，從首頁最多點 3 次
    graph = {}
    for k, p in pages.items():
        graph[k] = set()
        for href in p.links:
            url = urljoin(SITE + k, unescape(href)).split("#")[0].split("?")[0]
            if url.startswith(SITE):
                to = url[len(SITE) :]
                r.check(to in pages, f"{k} 壞連結 {href}")
                graph[k].add(to)
    depth, todo = {"": 0}, deque([""])
    while todo:
        k = todo.popleft()
        for to in graph[k]:
            if to in pages and to not in depth:
                depth[to] = depth[k] + 1
                todo.append(to)
    r.check(set(depth) == set(pages), f"孤兒頁 {set(pages) - set(depth)}")
    r.check(max(depth.values()) <= 3, f"最深 {max(depth.values())} 層")

    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}loc"
    locs = [x.text for x in ET.parse(DIST / "sitemap.xml").iter(ns)]
    r.check(sorted(locs) == sorted(SITE + k for k in index), "sitemap 和頁面對不起來")
    r.check(f"Sitemap: {SITE}sitemap.xml" in (DIST / "robots.txt").read_text(), "robots.txt")
    words = {e["word"] for e in EVENTS}
    r.check(words <= set(INTROS), f"沒有介紹：{words - set(INTROS)}")
    r.check(
        all(sum(0.5 if c.isascii() else 1 for c in t) <= 17 for _, t, _ in INTROS.values()),
        "介紹超過 17 個字",
    )
    print(f"共 {len(pages)} 頁，可收錄 {len(index)} 頁，從首頁最多點 {max(depth.values())} 次")
    return r.done("搜尋架構")


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
