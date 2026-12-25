"""活動頁：標題、三段票根、資訊表、問答、來源"""

import re
from datetime import date, timedelta
from html import escape as h
from urllib.parse import urlencode

from data import EVENTS, IP_SLUG, IPS, TYPES

from .. import link as links
from .. import schema
from ..facts import md, md_short, period, text_width, venue
from ..link import link
from ..parts import add_button, crumb, event_url, tags
from ..settings import SITE

# 沒有其他提醒時的入場說明，不用重複寫
PLAIN = ("需購票入場", "免費入場；來源沒有提到需要預約")
ENTRY = {"free": "免費入場", "ticket": "要先買票", "book": "要先預約", "unknown": "未確認"}
NEED = {
    "free": "目前查到不用預約",
    "ticket": "要先買票",
    "book": "要先預約",
    "unknown": "要不要預約，目前還不確定",
}


def _calendar(e):
    """打開 Google 日曆新增活動的畫面，資料都先填好。整天活動的結束日要多加一天"""
    end = date.fromisoformat(e["end"] or e["start"]) + timedelta(days=1)
    return "https://calendar.google.com/calendar/render?" + urlencode(
        {
            "action": "TEMPLATE",
            "text": e["name"],
            "dates": f"{e['start'].replace('-', '')}/{end:%Y%m%d}",
            "location": f"{venue(e)[0]} {e['spot']} {venue(e)[3]}",
            "details": f"{SITE}events/{e['slug']}/",
        }
    )


def _title(e):
    """跑馬燈標題。重複的名稱由 CSS 畫出來，網頁文字裡只有一份"""
    name, speed = h(e["name"]), max(30, round(text_width(e["name"]) * 6.4))
    copies = f'<span aria-hidden="true" data-t="{name}"></span>' * 7
    return f'<div class="mq"><div style="animation-duration:{speed}s"><h1>{name}</h1>{copies}</div></div>'


def _ticket(e):
    """三段票根：展期、地點、入場"""
    v = venue(e)
    if e["entry"] == "需購票入場":
        note = e["price"]
    elif e["entry"] in PLAIN:
        note = "目前查到不用預約"
    else:
        note = re.sub("^入場方式官方", "官方", e["entry"])
    hours = re.sub("（[^）]*）", "", e["hours"])
    if not re.search(r"\d|^依", hours):
        hours = "時間" + hours
    dates = md_short(e["start"]) + ("–" + md_short(e["end"]) if e["end"] else " 起")
    seg = [("展期", dates, hours), ("地點", v[1], f"{v[0]} {e['spot']}"), ("入場", ENTRY[e["rule"]], note)]
    return "".join(
        f'<span class="seg"><span>{a}</span> <b>{h(b)}</b> <small>{h(c)}</small></span>' for a, b, c in seg
    )


def _table(e):
    v = venue(e)
    closed = f"，{'、'.join(md(x) for x in e['closed'])}休館" if e["closed"] else ""
    rows = [
        ("展期", period(e) + closed),
        ("時間", e["hours"]),
        ("地點", f"{v[0]} {e['spot']}"),
        ("地址", v[3]),
        ("費用", e["price"]),
        ("入場", e["entry"]),
        ("贈品", e["bonus"]),
        ("提醒", e["note"]),
        ("年齡", e["age"]),
    ]
    body = "".join(f"<tr><th scope=row>{a}</th><td>{h(b)}</td></tr>" for a, b in rows if b)
    return (
        '<table class="info"><tbody><tr><th scope="row">活動</th>'
        f'<td class="evname">{h(e["name"])}</td></tr>{body}</tbody></table>'
    )


def _questions(e):
    """[(問題, 答案)]。每個問題和答案都帶活動名稱，單獨拿出來看也懂"""
    who = e["word"] + TYPES[e["type"]][0]
    if sum((x["word"], x["type"]) == (e["word"], e["type"]) for x in EVENTS) > 1:
        who = venue(e)[1] + who  # 同一作品有兩檔時，加上場館才分得出來
    need = f"{who}{NEED[e['rule']]}。" + ("" if e["entry"] in PLAIN else e["entry"] + "。")
    if e["end"]:
        until = f"{who}到 {e['end'][:4]} 年 {md(e['end'])}。"
    else:
        until = f"{who}的結束日，官方還沒公布。"
    questions = [
        (f"{who}需要預約嗎？", need),
        (f"{who}到什麼時候？", until),
        (f"{who}有什麼看點？", "、".join(e["hi"]) + "。"),
    ]
    if e["age"]:
        questions.append((f"未滿 18 歲可以去{who}嗎？", e["age"] + "。"))
    return questions


def _qa(e, questions):
    points = "".join(f"<li>{h(x)}</li>" for x in e["hi"])
    out = [f"<div><h2>{h(q)}</h2><p>{h(a)}</p></div>" for q, a in questions[:2]]
    out.append(f"<div><h2>{h(questions[2][0])}</h2><ul>{points}</ul></div>")
    out += [f"<div><h2>{h(q)}</h2><p>{h(a)}</p></div>" for q, a in questions[3:]]
    return f'<section class="qa">{"".join(out)}</section>'


def _sources(e):
    """來源分三種：官方排最前面，再來購票、報導"""

    def role(name):
        if any(x in name for x in ("購票", "KKTIX", "KKday", "Klook", "訂位")):
            return 1
        return 0 if any(x in name for x in ("官網", "官方", "粉專")) else 2

    out = ""
    for i, (name, url) in enumerate(sorted(e["src"], key=lambda x: role(x[0]))):
        out += (
            f'<a class="btn sc{" first" if i == 0 else ""}" href="{h(url)}" target="_blank" rel="noopener" '
            f'data-out="{e["slug"]}"><span>{("官方", "購票", "報導")[role(name)]}</span><b>{h(name)}</b>'
            '<i aria-hidden="true"></i></a>'
        )
    return f'<section class="side srcs"><h2>看詳細內容</h2>{out}</section>'


def _aside(e):
    """排進行程，和同一區的其他活動"""
    v = venue(e)
    near = [x for x in EVENTS if x is not e and venue(x)[2] == v[2]]
    near.sort(key=lambda x: (x["venue"] != e["venue"], x["start"]))
    links_near = "".join(
        f'<a class="near" href="{event_url(x)}">{h(x["name"])}<small>{venue(x)[1]}・{period(x)}</small></a>'
        for x in near[:4]
    )
    return (
        f'<aside class="stack"><div class="side"><h2>排進行程</h2>{add_button(e, "btn")}'
        f'<a class="btn" href="{link("check/")}">我的清單</a>'
        f'<a class="btn" href="{h(_calendar(e))}" target="_blank" rel="noopener" data-cal="{e["slug"]}">加到 Google 日曆</a></div>\n'
        f'<div class="side"><h2>{v[2]}還能逛</h2>{links_near or "<p>目前沒有其他活動。</p>"}'
        f'<a class="chip" href="{link(f"venues/{v[5]}/")}">{v[1]}所有活動</a>'
        f'<a class="chip" href="{link("ip/" + IP_SLUG[e["ip"]] + "/")}">{h(IPS[e["ip"]])}所有活動</a></div></aside>'
    )


def event(e):
    def page():
        v, kind = venue(e), TYPES[e["type"]][0]
        until = f"到{md(e['end'])}" if e["end"] else "開始，結束日還沒公布"
        summary = f"{e['name']}在{v[0]}{e['spot']}，{md(e['start'])}{until}。{e['entry']}。"
        path = [("首頁", ""), (kind, f"type/{e['type']}/"), (e["name"], None)]
        questions = _questions(e)
        media = "" if e["official"] else "。內容整理自媒體報導，出發前請以官方公告為準。"
        main = (
            f'{crumb(path)}<section class="hero"><div class="row">{tags(e)}</div>{_title(e)}</section>\n'
            f'<div class="two evt">{_sources(e)}\n'
            f'<article class="stack"><p class="answer">{_ticket(e)}</p>{_table(e)}\n{_qa(e, questions)}\n'
            f'<p class="src">最後整理：<time datetime="{e["checked"]}">{e["checked"].replace("-", "/")}</time>{media}</p></article>\n'
            f"{_aside(e)}</div>"
        )
        ld = [schema.event(e, summary), schema.breadcrumb(path), schema.faq(questions)]
        return f"{e['name']}｜展期、票價、要不要預約", summary, main, ld

    return page
