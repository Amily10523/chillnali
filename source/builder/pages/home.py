"""首頁：跑馬燈標題、推薦精選、篩選、活動卡"""

from html import escape as h

from data import CHECKED, EVENTS, FEATURED, TYPES

from .. import schema
from ..facts import venue
from ..frame import LINES
from ..link import link
from ..parts import add_button, event_url, grid, when
from ..settings import NAME

TITLE = "Chill Nali <em>趣哪裡</em>　下一展，<em>去哪？</em>"


def _pick(e, first):
    return (
        f'<li><a class="{"now" if first else ""}" data-pick="{e["slug"]}" href="{event_url(e)}">'
        f"<b>{h(e['word'])}</b><span>{venue(e)[1]}</span></a></li>"
    )


def _big(e, first):
    return (
        f'<article class="big{" now" if first else ""}" data-slug="{e["slug"]}"><a href="{event_url(e)}">'
        f'<h3>{h(e["name"])}</h3><span class="why">{h(e["hi"][0])}</span>{when(e)}</a>{add_button(e, "btn")}</article>'
    )


def _flap(c):
    """翻牌的一格：上半片和下半片"""
    return f'<span class="fl"><i class="a"><u>{c}</u></i><i class="b"><u>{c}</u></i></span>'


def _lead(featured):
    width = max(len(e["word"]) for e in featured)
    flaps = "".join(map(_flap, featured[0]["word"].ljust(width, "　")))
    picks = "".join(_pick(e, i == 0) for i, e in enumerate(featured))
    bigs = "".join(_big(e, i == 0) for i, e in enumerate(featured))
    return (
        '<section class="lead"><div class="intro"><h2>推薦精選</h2>'
        f'<p>Chill Nali 趣哪裡（chillnali）整理台北的角色<a href="{link("type/exhibition/")}">展覽</a>、<a href="{link("type/popup/")}">快閃店</a>和'
        f'<a href="{link("type/cafe/")}">聯名咖啡廳</a>，12 月到 3 月一次看。</p>'
        f'<ul class="picks">{picks}</ul></div>'
        f'<div class="board"><div class="flaps word3" aria-hidden="true">{flaps}</div>'
        f'<div class="under"><div class="bigs">{bigs}</div>'
        f'<p class="count"><span class="flaps num">{_flap("0") * 3}</span><span id="unit">天</span></p></div></div></section>'
    )


def _filters():
    def b(k, v, t, on=False):
        dot = f" dot-{v}" if v in TYPES else ""
        return f'<button class="chip{dot}" data-k="{k}" data-v="{v}" aria-pressed="{str(on).lower()}">{t}</button>'

    times = [
        ("weekend", "這週末"),
        ("future", "還沒開始"),
        ("2027-01", "1 月"),
        ("2027-02", "2 月"),
        ("2027-03", "3 月"),
    ]
    return (
        f'<section class="filters" id="filters"><div class="row">{b("when", "all", "全部", True)}'
        f'{"".join(b("when", v, t) for v, t in times)}</div>'
        '<input id="q" type="search" aria-label="找作品、活動或場館" placeholder="找作品、活動或場館，例如寶可夢" autocomplete="off">'
        f'<div class="row">{b("type", "all", "所有類型", True)}{"".join(b("type", k, v[0]) for k, v in TYPES.items())}'
        f'{b("free", "1", "免費入場")}<button class="chip more" data-open>{LINES}更多篩選 <small data-fn hidden></small></button>'
        "</div></section>"
    )


def home():
    featured = [next(e for e in EVENTS if e["slug"] == s) for s in FEATURED]
    events = sorted(EVENTS, key=lambda e: e["start"] <= CHECKED)
    main = (
        f'<div class="mq"><div><h1>{TITLE}</h1><span aria-hidden="true">{TITLE}</span></div></div>'
        f'{_lead(featured)}\n{_filters()}\n<section class="stack"><h2><span id="n">{len(EVENTS)}</span> 個活動</h2>'
        '<div class="row" id="picked" hidden></div>'
        f'<p class="empty" id="none" hidden>沒有符合的活動，換個條件試試。</p>{grid(events)}</section>'
    )
    return (
        f"{NAME}｜台北展覽、快閃店 2026/12–2027/3",
        f"{NAME}（chillnali）整理台北 {len(EVENTS)} 檔角色 IP 展覽、快閃店與聯名咖啡廳，展期、票價、要不要預約一頁看懂。",
        main,
        [schema.website(), schema.item_list("台北角色 IP 展覽、快閃店與聯名咖啡廳", events)],
    )
