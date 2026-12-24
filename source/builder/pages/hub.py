"""分類頁：依場館、類型、月份、作品"""

from collections import Counter
from html import escape as h

from data import CHECKED, EVENTS, IPS, VENUES

from .. import schema
from ..facts import md
from ..frame import LINES
from ..link import link
from ..parts import band, chips, grid
from ..settings import NAME

OTHERS = {"venue": "看其他場館", "ip": "看其他作品", "type": "看其他類型", "month": "看其他月份"}


def _others(kind, key):
    """下方只放同一類的其他分類：場館頁放場館、作品頁放作品，才不會誤會成「這個場館的某個月」"""
    only, note, more = None, "", ""
    if kind in ("venue", "ip"):  # 數量多，只放活動最多的 10 個；全部的在篩選選單裡
        what, total = ("場館", len(VENUES)) if kind == "venue" else ("作品", len(IPS))
        only = [k for k, _ in Counter(e[kind] for e in EVENTS).most_common() if k != key][:10]
        note = f"<p>這裡先列 {len(only)} 個，其他{what}請點橘色按鈕。</p>"
        more = f'<button class="chip more" data-open="{kind}">{LINES}全部 {total} 個{what}</button>'
    return (
        f'<section class="stack"><h2>{OTHERS[kind]}</h2>{note}<div class="row">{chips(kind, key, only)}{more}'
        f'<a class="chip" href="{link("")}">所有活動</a></div></section>'
    )


def hub(title, name, events, where, kind, key):
    def page():
        coming = [e for e in events if e["start"] > CHECKED]
        text = f"{where}目前收錄 {len(events)} 檔活動"
        free = sum(e["rule"] == "free" for e in events)
        if len(events) > 1 and free:
            text += f"，其中 {free} 檔免費入場"
        if coming:
            text += f"；接下來是{md(coming[0]['start'])}開始的{coming[0]['name']}"
        text += "。"
        path = [("首頁", ""), (name, None)]
        main = f"{band(title, f'<p>{h(text)}</p>', path)}{grid(events)}{_others(kind, key)}"
        return f"{title}｜{NAME}", text, main, [schema.breadcrumb(path), schema.item_list(title, events)]

    return page
