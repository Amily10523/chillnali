"""從活動資料算出來的東西：狀態、日期寫法、排序"""

import datetime as dt

from data import CHECKED, EVENTS, VENUES

day = dt.date.fromisoformat
BUILD = day(CHECKED)
RULE = {"free": "免費入場", "ticket": "要買票", "book": "要預約", "unknown": "規則未確認"}

EVENTS.sort(key=lambda e: (max(e["start"], CHECKED), e["end"] or "9999"))


def venue(e):
    return VENUES[e["venue"]]


def status(e):
    """回傳（代號, 顯示文字）。瀏覽器打開時會再依當天日期更新一次"""
    s = day(e["start"])
    n = day(e["end"]) if e["end"] else None
    if n and n < BUILD:
        return "ended", "已結束"
    if s > BUILD:
        return "upcoming", "即將開始" if (s - BUILD).days <= 14 else "未來活動"
    return ("ending", "快結束了") if n and (n - BUILD).days <= 7 else ("ongoing", "進行中")


def md(s):
    """12/25（五）"""
    d = day(s)
    return f"{d.month}/{d.day}（{'一二三四五六日'[d.weekday()]}）"


def md_short(s):
    """12/25"""
    return f"{int(s[5:7])}/{int(s[8:])}"


def period(e):
    return f"{md(e['start'])}–{md(e['end']) if e['end'] else '結束日未公布'}"


def next_date(e):
    """還沒開始就給開始日，已經開始就給結束日：（日期, 寫法, 開始／結束）"""
    x = e["start"] if e["start"] > CHECKED or not e["end"] else e["end"]
    return x, md_short(x), "開始" if x == e["start"] else "結束"


def in_month(e, month):
    return e["start"][:7] <= month and (not e["end"] or e["end"][:7] >= month)


def text_width(s):
    """中文字算 1，英文數字算 0.62，用來決定字要多大"""
    return sum(1.0 if ord(c) > 0x2E80 else 0.62 for c in s)
