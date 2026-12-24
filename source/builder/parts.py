"""每一頁都會用到的零件：活動卡、麵包屑、分類連結"""

from html import escape as h

from data import EVENTS, IP_SLUG, IPS, TYPES, VENUES
from data.intros import INTROS

from .facts import RULE, in_month, next_date, status, text_width, venue
from .link import link
from .settings import MONTHS

TYPE_CLASS = {"exhibition": "ex", "popup": "pop", "cafe": "cafe", "convention": "con"}
_order = {}


def event_url(e):
    return link(f"events/{e['slug']}/")


def tags(e):
    code, text = status(e)
    return (
        f'<span class="tag st s-{code}" data-st="{e["slug"]}">{text}</span>'
        f'<span class="tag ty ty-{TYPE_CLASS[e["type"]]}">{TYPES[e["type"]][0]}</span>'
        f'<span class="tag r-{e["rule"]}">{RULE[e["rule"]]}</span>'
    )


def add_button(e, cls):
    return f'<button class="{cls}" data-add="{e["slug"]}" aria-pressed="false">＋ 加入清單</button>'


def when(e):
    x, d, label = next_date(e)
    return (
        f'<span class="when"><time datetime="{x}"><b>{d}</b> {label}</time>'
        f'<span class="where">{venue(e)[0]}</span></span>'
    )


def _intro(e):
    """票面下緣的一句介紹，給不認識這個作品的人看"""
    if e["word"] not in INTROS:
        return ""
    kind, text, _ = INTROS[e["word"]]
    return f'<span class="say"><b>{h(kind)}</b>{h(text)}</span>'


def card(e):
    """首頁和分類頁的活動卡"""
    k = _order.setdefault(e["slug"], len(_order)) % 4
    word = e["word"]
    # 太長又有空格的名字會換行，寬度看最長的那一段
    width, small = text_width(word), ""
    if width > 4.4 and " " in word:
        width, small = max(map(text_width, word.split())), ";--m:52px"
    return (
        f'<article class="card k{k}" data-slug="{e["slug"]}"><a class="go" href="{event_url(e)}">'
        f'<span class="face"><span class="tags">{tags(e)}</span>'
        f'<b class="word" aria-hidden="true" style="--u:{width:.1f}{small}">{h(word)}</b>{_intro(e)}</span>'
        f'<span class="t"><h3>{h(e["name"])}</h3>{when(e)}</span></a>{add_button(e, "stub")}</article>'
    )


def grid(events):
    return f'<div class="grid">{"".join(map(card, events))}</div>'


def crumb(items):
    """麵包屑：[(名稱, 路徑)]，最後一項是目前頁面，路徑給 None"""
    return (
        '<nav class="crumb" aria-label="麵包屑">'
        + " › ".join(
            f"<span>{h(n)}</span>" if p is None else f'<a href="{link(p)}">{h(n)}</a>' for n, p in items
        )
        + "</nav>"
    )


def band(title, body, path=()):
    """滿版深藍標題區：麵包屑、大標、一句說明"""
    top = crumb(path) if path else ""
    return f'<section class="hero band">{top}<h1>{h(title)}</h1>{body}</section>'


def chips(kind, skip=None, only=None):
    """分類連結。都是真的連結，搜尋引擎跟著走得到；首頁點了會變成篩選。skip 不列、only 只列這些"""

    def one(key, path, text, count=0):
        if key == skip or (only is not None and key not in only):
            return ""
        small = f" <small>{count}</small>" if count else ""
        return f'<a class="chip" data-g="{kind}" data-v="{h(key)}" href="{link(path)}">{h(text)}{small}</a>'

    def count(test):
        return sum(map(test, EVENTS))

    if kind == "venue":
        l = [one(k, f"venues/{v[5]}/", v[1], count(lambda e: e["venue"] == k)) for k, v in VENUES.items()]
    elif kind == "month":
        l = [one(k, f"month/{k}/", f"{int(k[5:])} 月", count(lambda e: in_month(e, k))) for k, _ in MONTHS]
    elif kind == "type":
        l = [one(k, f"type/{k}/", v[0], count(lambda e: e["type"] == k)) for k, v in TYPES.items()]
    else:
        l = [one(k, f"ip/{IP_SLUG[k]}/", n) for k, n in IPS.items()]
    return "".join(l)
