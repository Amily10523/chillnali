#!/usr/bin/env python3
"""python3 sheet.py 審核資料夾 → 資料審核表.xlsx（上傳到 Google 雲端硬碟會變成試算表）"""

import datetime as dt
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

from builder.facts import RULE, venue
from data import EVENTS, HOLD, TYPES
from data.categories import VENUES as ALL_VENUES

R = Path(sys.argv[1])
INK, ASK = "1F4DB8", "FF9A5C"
day = dt.date.fromisoformat
read = lambda n: json.loads((R / n).read_text(encoding="utf-8")) if (R / n).exists() else []
audit = {a["slug"]: a for n in ("audit.json", "audit_new.json", "audit_ximen.json") for a in read(n)}
fill = lambda c: PatternFill("solid", fgColor=c)
font = lambda **k: Font(name="Noto Sans TC", size=k.pop("size", 11), **k)
wb = Workbook()


def table(name, head, rows, widths, manual):
    ws = wb.create_sheet(name)
    ws.append(head)
    for r in rows:
        ws.append(r)
    for i, w in enumerate(widths, 1):
        c = ws.cell(1, i)
        ws.column_dimensions[c.column_letter].width = w
        mine = c.value in manual
        c.font, c.fill = font(bold=True, color="132F78" if mine else "FFFFFF"), fill(ASK if mine else INK)
        c.alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 32
    line = Border(bottom=Side(style="thin", color="D3DDF1"))
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font, c.border, c.alignment = font(), line, Alignment(vertical="center", wrap_text=True)
            if isinstance(c.value, dt.date):
                c.number_format = "yyyy/mm/dd"
            if str(c.value).startswith("http"):
                c.hyperlink, c.font = c.value, font(color=INK, underline="single")
    ws.freeze_panes, ws.auto_filter.ref = "C2", ws.dimensions
    ws.sheet_view.showGridLines = False
    return ws


def choices(ws, cells, options):
    v = DataValidation(type="list", formula1=f'"{",".join(options)}"', allow_blank=True)
    ws.add_data_validation(v)
    v.add(cells)


def color(ws, col, colors):
    for k, c in colors.items():
        ws.conditional_formatting.add(f"{col}2:{col}200", FormulaRule(formula=[f'${col}2="{k}"'], fill=fill(c)))


def review(e):
    """（優先, 狀態, AI 初審, 要確認什麼）"""
    a = audit.get(e["slug"], {"verdict": "human"})
    left = a.get("left_for_human") or ""
    if e["age"]:
        ask = "未滿 18 歲能不能入場，要看主辦公告"
        left = f"{left}；{ask}" if left else ask
    if not left:
        return "低", "AI 已核對", {"ok": "資料正確"}.get(a["verdict"], "已修正"), ""
    low = left.startswith("優先度低")
    left = left.replace("優先度低：", "")
    if a["verdict"] == "human":
        return ("中" if low else "高"), "待審核", "還不能確認", left
    return "中", "待審核", {"ok": "主要資料正確"}.get(a["verdict"], "已修正"), left


rows = []
for e in EVENTS:
    p, s, ai, ask = review(e)
    src = [u for _, u in e["src"]][:3] + [None] * 3
    rows.append(
        [p, e["name"], s, ask, None, None, None, ai, TYPES[e["type"]][0], f"{venue(e)[0]} {e['spot']}"]
        + [day(e["start"]), day(e["end"]) if e["end"] else "未公布", e["hours"]]
        + [f"{RULE[e['rule']]}：{e['entry']}", e["price"], *src[:3], day(e["checked"]), e["slug"]]
    )
rows.sort(key=lambda r: ("高中低".index(r[0]), r[10]))
head = [
    "優先",
    "活動",
    "狀態",
    "要確認什麼",
    "審核人",
    "審核日期",
    "備註",
    "AI 初審",
    "類型",
    "場館",
    "開始日",
    "結束日",
    "時間",
]
head += ["入場", "費用", "來源 1", "來源 2", "來源 3", "整理日", "網頁代碼"]
ws = table(
    "活動審核",
    head,
    rows,
    [7, 34, 13, 44, 11, 13, 26, 14, 13, 30, 12, 12, 30, 36, 28, 34, 34, 34, 12, 34],
    {"狀態", "審核人", "審核日期", "備註"},
)
choices(ws, "C2:C200", ["待審核", "已核對", "有疑問", "AI 已核對"])
choices(ws, "E2:E200", ["楊孟璇", "李佩羽"])
color(ws, "C", {"待審核": "FFF3C4", "已核對": "CDEBD7", "有疑問": "FFD3BF", "AI 已核對": "DCE8FB"})
color(ws, "A", {"高": "FFD3BF"})

live = {u for e in EVENTS for _, u in e["src"]}
names = {e["name"][:6] for e in EVENTS}
hold = [
    [h["name"], h["reason"], h["start"], h["end"] or "未公布", h["venue"], h["url"], None] for h in read("hold.json")
]
hold = [
    [e["name"], e["hold"], day(e["start"]), day(e["end"]) if e["end"] else "未公布"]
    + [f"{ALL_VENUES[e['venue']][0]} {e['spot']}", e["src"][0][1], None]
    for e in HOLD
] + hold
table(
    "先不上架",
    ["活動", "為什麼先不放", "開始日", "結束日", "地點", "來源", "你的決定"],
    hold,
    [38, 46, 13, 13, 34, 46, 22],
    {"你的決定"},
)

used = {}
for e in EVENTS:
    for n, u in e["src"]:
        used.setdefault(u, [n, []])[1].append(e["word"])
kinds = {}
for n in ("sources_malls.json", "sources_cafes.json", "sources_museums.json"):
    for name, url, kind, what in read(n):
        kinds.setdefault(url, [name, url, kind, what, "每週", day("2026-12-25"), None, None])
lists = list(kinds.values())
for u, (n, w) in used.items():
    if u not in kinds:
        k = (
            "售票平台"
            if any(x in u for x in ("klook", "kkday", "kktix", "inline"))
            else "官方" if any(x in n for x in ("官網", "官方", "粉專")) else "媒體"
        )
        w = list(dict.fromkeys(w))
        lists.append(
            [
                n,
                u,
                k,
                "用在：" + "、".join(w[:5]) + (f" 等 {len(w)} 檔" if len(w) > 5 else ""),
                "需要時",
                day("2026-12-25"),
                None,
                None,
            ]
        )
lists.sort(
    key=lambda r: (
        r[4] != "每週",
        ["官方", "售票平台", "媒體"].index(r[2]) if r[2] in ("官方", "售票平台", "媒體") else 3,
        r[0],
    )
)
table(
    "來源清單",
    ["名稱", "網址", "類型", "用途", "多久看一次", "上次檢查", "檢查人", "備註"],
    lists,
    [26, 54, 11, 46, 12, 13, 11, 30],
    {"檢查人", "備註"},
)

ws = wb.active
ws.title = "說明"
n = len(rows) + 1
info = [
    ("Chill Nali 趣哪裡｜資料審核表", None),
    ("流程", "AI 找活動 → AI 初審 → 有問題的留給人看 → 更新網站"),
    ("先看哪些", "「活動審核」裡優先是「高」的，再看「先不上架」要不要放"),
    ("你要填的欄位", "橘色標題的欄位"),
    ("已核對", "你看過，和官方公告一致"),
    ("AI 已核對", "AI 查過，沒有留下問題；你不用再看，想抽查也可以"),
    ("有疑問", "和官方不一致，請寫在備註"),
    (None, None),
    ("目前進度", None),
    *[(k, f"=COUNTIF('活動審核'!C2:C{n},\"{k}\")") for k in ("待審核", "AI 已核對", "已核對", "有疑問")],
    ("活動總數", f"=COUNTA('活動審核'!B2:B{n})"),
]
for r in info:
    ws.append(r)
ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 22, 72
ws.sheet_view.showGridLines = False
for row in ws.iter_rows():
    ws.row_dimensions[row[0].row].height = 28
    for c in row:
        c.font = font(size=12, bold=c.column == 1)
        c.alignment = Alignment(vertical="center", horizontal="left", wrap_text=True)
ws["A1"].font, ws["A9"].font = font(size=18, bold=True), font(size=14, bold=True)
wb.save(R / "資料審核表.xlsx")
print(
    {k: sum(r[2] == k for r in rows) for k in ("待審核", "AI 已核對")},
    {k: sum(r[0] == k for r in rows) for k in "高中低"},
    len(lists),
    len(hold),
)
for r in rows:
    if r[0] == "高":
        print("高", r[1], "｜", r[3])
