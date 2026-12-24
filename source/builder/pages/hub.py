"""分類頁：依場館、類型、月份、作品"""

from html import escape as h

from data import CHECKED

from .. import schema
from ..facts import md
from ..parts import chips, crumb, grid
from ..settings import NAME


def hub(title, name, events, where):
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
        main = (
            f'{crumb(path)}<section class="hero"><h1>{h(title)}</h1><p>{h(text)}</p></section>{grid(events)}'
            f'<section class="stack"><h2>看其他月份</h2><div class="row">{chips("month")}</div></section>'
        )
        return f"{title}｜{NAME}", text, main, [schema.breadcrumb(path), schema.item_list(title, events)]

    return page
