"""頁首、頁尾、左側的更多篩選"""

from data import EVENTS, TYPES

from .link import link
from .parts import chips
from .settings import MONTHS

LOGO = (
    '<svg width="42" height="42" viewBox="0 0 46 46" aria-hidden="true">'
    '<rect x="3" y="3" width="40" height="40" rx="12" fill="#fff" stroke="#1F4DB8" stroke-width="2"/>'
    '<path d="M23 10c-5.2 0-8.8 3.8-8.8 8.7 0 6.2 8.8 14.3 8.8 14.3s8.8-8.1 8.8-14.3C31.8 13.8 28.2 10 23 10z" '
    'fill="#FF9A5C" stroke="#1F4DB8" stroke-width="2.5"/>'
    '<circle cx="23" cy="18.6" r="3.4" fill="#fff" stroke="#1F4DB8" stroke-width="2"/></svg>'
)
LINES = (
    '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.4" '
    'stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h11M4 17h16"/></svg>'
)


def header():
    return (
        f'<header><div class="wrap"><a class="logo" href="{link("")}">{LOGO}'
        "<span>Chill Nali <b>趣哪裡</b></span></a>"
        f'<nav class="main" aria-label="主選單"><a class="btn" href="{link("")}">找活動</a>'
        f'<a class="btn hot" href="{link("check/")}">這天想去哪 <span data-count>0</span></a></nav></div></header>'
    )


def drawer():
    """class 有 hm 的只在首頁出現（只有首頁能篩選）"""

    def quick(group, value, text, cls="chip"):
        return f'<button class="{cls}" data-g="{group}" data-v="{value}">{text}</button>'

    return (
        '<button class="tab" data-open aria-haspopup="dialog" aria-label="拉出更多篩選">'
        f'{LINES}<span>篩選</span><small data-fn hidden></small><i aria-hidden="true"></i></button>'
        '<dialog id="drawer" aria-labelledby="dt"><div class="dh"><h2 id="dt">更多篩選</h2>'
        '<button class="btn" data-close aria-label="關閉篩選">✕</button></div><div class="db">'
        f'<h3>時間</h3><div class="row">{quick("when", "weekend", "這週末", "chip hm")}'
        f'{quick("when", "future", "還沒開始", "chip hm")}{chips("month")}</div>'
        f'<h3>類型</h3><div class="row">{chips("type")}</div>'
        f'<h3 class="hm">入場</h3><div class="row hm">{quick("free", "1", "免費入場")}</div>'
        f'<h3 data-part="venue">場館</h3><div class="row">{chips("venue")}</div>'
        f'<h3 data-part="ip">作品</h3><div class="row">{chips("ip")}</div></div>'
        '<div class="df"><button class="btn" data-clear>全部清除</button>'
        f'<button class="btn go2" data-close>看 <span data-res>{len(EVENTS)}</span> 個活動</button></div></dialog>'
    )


def footer():
    types = "".join(f'<a href="{link(f"type/{k}/")}">{v[0]}</a>' for k, v in TYPES.items())
    months = "".join(f'<a href="{link(f"month/{k}/")}">{int(k[5:])} 月</a>' for k, _ in MONTHS)
    return (
        f'<footer><div class="wrap"><div class="row"><a href="{link("about/")}">關於趣哪裡</a>{types}{months}</div>'
        "<p>展期與入場規則以官方公告為準。角色與作品名稱屬原權利人所有。</p></div></footer>"
        '<button class="up" aria-label="回到最上面"><i aria-hidden="true"></i><span>回頂部</span></button>'
    )
